"""
Build the API reference: a hub site plus one Zensical site per client.

    build_docs.py                    # Every client under clients/
    build_docs.py --clients s3 ec2   # Only these, with a hub that lists only them
    build_docs.py --jobs 4           # Build at most 4 projects at once

Each run deletes site/ and build/docs/ and starts over. generate_doc_project.py
writes a project per site, `zensical build` builds each one, and the sites are
moved into the layout they're published in under SITE_URL:

    build/docs/<name>/       The generated project of each client, and hub/
    build/docs/<name>.log    Its log, which is also printed when it finishes
    build/docs/clients.json  The clients every client site's sidebar lists
    site/                    The hub at the root, each client at clients/<name>/

Each project's log is printed in one piece when it finishes, between a line that
starts it and one with the project's result, so a CI job's output holds every
log. The release pipeline runs `make docs` and publishes site/ as it is.
"""

import argparse
import logging
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import IO

from generate_doc_project import REPO_ROOT, Client, write_clients

CLIENTS_DIR = REPO_ROOT / "clients"
PROJECTS_DIR = REPO_ROOT / "build" / "docs"
SITE_DIR = REPO_ROOT / "site"
GENERATOR = Path(__file__).with_name("generate_doc_project.py")
# The zensical command installed alongside this Python.
ZENSICAL = Path(sys.executable).with_name("zensical")
HUB = "hub"
# The format of the generators' log lines, which this script's lines share.
LOG_FORMATTER = logging.Formatter(
    "[%(asctime)s - %(name)s - %(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("build_docs")
# Lines of a failed project's log to repeat at the end of the output.
LOG_TAIL = 30


def find_clients(names: list[str] | None) -> list[Client]:
    """Return the named clients, or every client under clients/ if none are named."""
    clients = {
        client.name: client
        for path in sorted(CLIENTS_DIR.iterdir())
        if (client := Client.from_dir(path))
    }
    if names is None:
        return list(clients.values())
    if unknown := sorted(set(names) - clients.keys()):
        raise SystemExit(
            f"Unknown clients: {', '.join(unknown)}. Available: {', '.join(clients)}"
        )
    return [clients[name] for name in dict.fromkeys(names)]


class Commands:
    """The commands the build is running, so that Ctrl-C can stop them.

    Ctrl-C sends SIGINT, which Zensical doesn't act on until its build is done,
    so stop() sends SIGTERM, which stops it at once.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._running: set[subprocess.Popen[bytes]] = set()
        self._stopped = False

    def run(self, command: list[str], cwd: Path, log: IO[str]) -> int:
        """Run a command to completion and return its exit code, or 1 once stopped."""
        with self._lock:
            if self._stopped:
                return 1
            process = subprocess.Popen(
                command, cwd=cwd, stdout=log, stderr=subprocess.STDOUT
            )
            self._running.add(process)
        try:
            return process.wait()
        finally:
            with self._lock:
                self._running.discard(process)

    def stop(self) -> None:
        """Stop the running commands, and run no more."""
        with self._lock:
            self._stopped = True
            for process in self._running:
                process.terminate()


COMMANDS = Commands()


def build_project(
    name: str, generate_args: list[str], generate_only: bool
) -> tuple[bool, float]:
    """Generate one project and build its site, logging both to <name>.log.

    Returns whether it succeeded and how many seconds it took.
    """
    start = time.monotonic()
    project_dir = PROJECTS_DIR / name
    try:
        with (PROJECTS_DIR / f"{name}.log").open("w") as log:
            action = "Generating" if generate_only else "Building"
            _log_to(log, f"⏳ {action} {name} docs")
            # The generator logs its own progress.
            generate = [sys.executable, str(GENERATOR), *generate_args]
            success = COMMANDS.run(generate, REPO_ROOT, log) == 0
            if success and not generate_only:
                _log_to(log, f"Building the {name} site with zensical build")
                # --clean: the cache doesn't notice changes to the Python sources.
                build = [str(ZENSICAL), "build", "--clean", "-f", "zensical.toml"]
                success = COMMANDS.run(build, project_dir, log) == 0
        return success, time.monotonic() - start
    finally:
        # Zensical's cache is larger than the site, and no build reuses it, so
        # drop it before every client's adds up to more than the sites.
        shutil.rmtree(project_dir / ".cache", ignore_errors=True)


def issues(name: str) -> str | None:
    """Return Zensical's summary of a project's warnings, if it had any."""
    for line in (PROJECTS_DIR / f"{name}.log").read_text().splitlines():
        if line.endswith(("issue found", "issues found")) and line != "No issues found":
            return line
    return None


def assemble(clients: list[Client]) -> None:
    """Move every site into the published layout."""
    sites = f"the hub and {len(clients)} client site{'' if len(clients) == 1 else 's'}"
    logger.info(f"⏳ Merging {sites} into {SITE_DIR.relative_to(REPO_ROOT)}/")
    (PROJECTS_DIR / HUB / "site").rename(SITE_DIR)
    for client in clients:
        (PROJECTS_DIR / client.name / "site").rename(SITE_DIR / "clients" / client.name)


def main() -> int:
    """Main entry point for building the API reference."""
    parser = argparse.ArgumentParser(description="Build the API reference.")
    parser.add_argument(
        "--clients",
        nargs="+",
        metavar="NAME",
        help="Build only these clients, named as in clients/aws-sdk-NAME",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=os.cpu_count() or 4,
        help="Projects to build at once (default: the number of CPUs)",
    )
    parser.add_argument(
        "--generate-only",
        action="store_true",
        help="Write the projects without building their sites",
    )
    args = parser.parse_args()
    clients = find_clients(args.clients)
    # Report each project as it finishes, even when the output is a CI log.
    sys.stdout.reconfigure(line_buffering=True)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(LOG_FORMATTER)
    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)

    for path in (SITE_DIR, PROJECTS_DIR):
        shutil.rmtree(path, ignore_errors=True)
    PROJECTS_DIR.mkdir(parents=True)
    # Every site's sidebar lists the clients, so each client project reads them
    # from one file rather than from every client's sources.
    sidebar = PROJECTS_DIR / "clients.json"
    write_clients(clients, sidebar)

    projects = {
        HUB: [
            "hub",
            str(PROJECTS_DIR / HUB),
            *(str(c.source_dir.parent) for c in clients),
        ],
    }
    # The largest clients take the longest, so start them first.
    for client in sorted(clients, key=_source_size, reverse=True):
        projects[client.name] = [
            "client",
            str(client.source_dir.parent),
            str(PROJECTS_DIR / client.name),
            "--sidebar",
            str(sidebar),
        ]

    action = "Generating" if args.generate_only else "Building"
    count = f"{len(clients)} client{'' if len(clients) == 1 else 's'}"
    logger.info(f"{action} the hub and {count} with {args.jobs} jobs")
    start = time.monotonic()
    failed = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {
            pool.submit(build_project, name, a, args.generate_only): name
            for name, a in projects.items()
        }
        try:
            # Count only the clients, so the total matches the client count.
            done = 0
            for future in as_completed(futures):
                name = futures[future]
                success, seconds = future.result()
                print((PROJECTS_DIR / f"{name}.log").read_text(), end="")
                progress = ""
                if name != HUB:
                    done += 1
                    progress = f"[{done}/{len(clients)}] "
                if not success:
                    failed.append(name)
                    logger.error(f"❌ {progress}{name} failed in {seconds:.0f}s")
                elif summary := issues(name):
                    logger.warning(
                        f"⚠️ {progress}{name} done in {seconds:.0f}s ({summary})"
                    )
                else:
                    logger.info(f"✅ {progress}{name} done in {seconds:.0f}s")
        except KeyboardInterrupt:
            # Stop the running projects and cancel the rest, so nothing goes on
            # writing to build/docs after Ctrl-C.
            pool.shutdown(wait=False, cancel_futures=True)
            COMMANDS.stop()
            raise

    for name in sorted(failed):
        log = PROJECTS_DIR / f"{name}.log"
        tail = log.read_text().splitlines()[-LOG_TAIL:]
        logger.error(f"❌ {name} failed. The end of its log:")
        print(*tail, sep="\n")
    if failed:
        return 1

    if not args.generate_only:
        assemble(clients)
    output = PROJECTS_DIR if args.generate_only else SITE_DIR
    logger.info(f"✅ Wrote {output} in {time.monotonic() - start:.0f}s")
    return 0


def _log_to(log: IO[str], message: str) -> None:
    """Write a line to a project's log in the format of the generator's lines."""
    record = logging.makeLogRecord(
        {"name": logger.name, "levelname": "INFO", "msg": message}
    )
    log.write(LOG_FORMATTER.format(record) + "\n")
    log.flush()


def _source_size(client: Client) -> int:
    return sum(f.stat().st_size for f in client.package_dir.rglob("*.py*"))


if __name__ == "__main__":
    sys.exit(main())
