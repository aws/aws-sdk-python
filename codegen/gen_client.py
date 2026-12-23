#!/usr/bin/env python3
"""Regenerate aws-sdk-python clients from service models via smithy-python codegen.

Usage: python codegen/gen_client.py (--all | <name>...) [--pinned] [--jobs N]
       python codegen/gen_client.py (--all | <name>...) --java [--pinned] [--batch-size N]
  <name> accepts dynamodb, aws_sdk_dynamodb, aws-sdk-dynamodb, or bedrock-runtime forms.
  The Python generator runs one client per job, from the smithy-python checkout in
  $SMITHY_PYTHON, or with --pinned from the commit in codegen/smithy-python.toml.
  --java runs the Java generator instead, which no make target uses. With --pinned it
  builds from the pinned commit; without it, from the local Maven cache.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

CODEGEN_DIR = Path(__file__).resolve().parent
REPO = CODEGEN_DIR.parent
MODELS = CODEGEN_DIR / "aws-models"
CLIENTS = REPO / "clients"
OVERLAYS = REPO / "scripts" / "client-overlays"
PROJECT = "aws-sdk-python-codegen"
META_PACKAGE = "aws-sdk-python"
DEFAULT_BATCH_SIZE = 25
POINTER = CODEGEN_DIR / "smithy-python.toml"
PINNED_DIR = CODEGEN_DIR / ".smithy-python"

# Paths codegen never emits; they survive the pre-generation delete. A path codegen
# does emit but that must differ from codegen output belongs in codegen/integrations,
# or in client-overlays when the difference is one client's hand edit.
KEEP = (
    ".changes",
    "CHANGELOG.md",
    "examples",
    "tests/functional",
    "tests/integration",
)

# The integration tests of these clients set up resources with boto3; values are
# the services they call, which select the matching types-boto3-lite stubs.
CLIENTS_REQUIRING_BOTO3 = {
    "aws-sdk-lex-runtime-v2": ["iam", "lexv2-models", "sts"],
}

# Clients whose tests call another client of this repo, resolved from source.
CLIENTS_REQUIRING_CLIENTS = {
    "aws-sdk-connecthealth": ["aws-sdk-s3"],
    "aws-sdk-transcribe-streaming": ["aws-sdk-iam", "aws-sdk-s3", "aws-sdk-sts"],
}

# Shared test helpers, such as dual_mode, live in the repo-root tests/ folder.
SHARED_TEST_PATH = (
    ("[tool.pytest.ini_options]\n", 'pythonpath = ["../../tests"]'),
    # CAUTION: setting extraPaths drops pyright's implicit src, so list it too.
    ("[tool.pyright]\n", 'extraPaths = ["src", "../../tests"]'),
)


@dataclass(frozen=True)
class Service:
    model: Path
    shape_id: str
    slug: str


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true")
    group.add_argument("names", nargs="*", default=[])
    parser.add_argument("-b", "--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument("--pinned", action="store_true")
    parser.add_argument("--java", action="store_true")
    parser.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 1)
    args = parser.parse_args()
    if args.batch_size < 1:
        sys.exit("--batch-size must be at least 1")
    if args.jobs < 1:
        sys.exit("--jobs must be at least 1")
    services = (
        load_services() if args.all else [_resolve_service(n) for n in args.names]
    )
    if not services:
        sys.exit("no clients selected")

    if args.java and args.pinned:
        with _pinned_codegen(_pinned_commit()) as gradle_args:
            _generate(services, args.batch_size, gradle_args)
    elif args.java:
        _generate(services, args.batch_size, [])
    elif args.pinned:
        with _pinned_checkout(_pinned_commit()):
            _generate_python(services, args.jobs)
    else:
        _generate_python(services, args.jobs)


def _generate(services: list[Service], batch_size: int, gradle_args: list[str]) -> None:
    for start in range(0, len(services), batch_size):
        batch = services[start : start + batch_size]
        _build(batch, gradle_args)
        for service in batch:
            _install_client(service.slug)


def _generate_python(services: list[Service], jobs: int) -> None:
    started = time.monotonic()
    # Running uv once up front syncs the checkout, so the workers don't race to.
    subprocess.run(
        [*_python_codegen(), "--version"], check=True, stdout=subprocess.DEVNULL
    )
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        timings = list(pool.map(_generate_python_client, services))
    for slug, seconds in sorted(timings, key=lambda t: t[1], reverse=True)[:5]:
        print(f"slowest: {slug} {seconds:.1f}s")
    print(f"generated {len(services)} client(s) in {time.monotonic() - started:.1f}s")


def _generate_python_client(service: Service) -> tuple[str, float]:
    started = time.monotonic()
    output = CODEGEN_DIR / "build" / "python" / service.slug
    shutil.rmtree(output, ignore_errors=True)
    subprocess.run(
        [
            *_python_codegen(),
            "generate",
            "client",
            "--service",
            service.shape_id,
            "--model",
            str(service.model),
            "--output",
            str(output),
            "--package",
            _package(service.slug),
            "--package-version",
            _client_version(service.slug),
        ],
        check=True,
    )
    _install_client(service.slug, output)
    return service.slug, time.monotonic() - started


def _python_codegen() -> list[str]:
    smithy_python = _smithy_python()
    # CAUTION: the integrations depend on smithy-python, which uv would otherwise
    # resolve from PyPI into the overlay, shadowing the checkout's generator.
    return [
        "uv",
        "run",
        "--project",
        str(smithy_python),
        "--frozen",
        "--with-editable",
        str(smithy_python / "packages" / "smithy-python"),
        "--with-editable",
        str(CODEGEN_DIR / "python"),
        "smithy-python",
    ]


def _pinned_commit() -> str:
    with POINTER.open("rb") as f:
        commit = tomllib.load(f)["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        sys.exit(f"{POINTER}: commit must be a full 40-character hash, got {commit!r}")
    return commit


@contextmanager
def _pinned_codegen(commit: str) -> Iterator[list[str]]:
    # Every develop commit carries the same nominal version, so a shared ~/.m2 is
    # last-publish-wins; a private repo guarantees the jars come from this commit.
    m2 = PINNED_DIR / "m2"
    gradle_args = [f"-Dmaven.repo.local={m2}"]
    with _pinned_checkout(commit) as worktree:
        marker = m2 / "smithy-python-commit"
        if not (marker.exists() and marker.read_text() == commit):
            print(f"publishing smithy-python codegen at {commit}")
            codegen = worktree / "codegen"
            subprocess.run(
                [
                    str(codegen / "gradlew"),
                    "-p",
                    str(codegen),
                    *gradle_args,
                    ":core:publishToMavenLocal",
                    ":aws:core:publishToMavenLocal",
                    "-q",
                ],
                check=True,
            )
            marker.write_text(commit)
        yield gradle_args


@contextmanager
def _pinned_checkout(commit: str) -> Iterator[Path]:
    colocated = _smithy_python()
    if not (colocated / ".git").exists():
        sys.exit(f"no smithy-python checkout at {colocated}")
    git = ["git", "-C", str(colocated)]
    if subprocess.run([*git, "cat-file", "-e", f"{commit}^{{commit}}"]).returncode:
        subprocess.run([*git, "fetch", "origin", commit], check=True)

    worktree = PINNED_DIR / commit
    subprocess.run([*git, "worktree", "prune"], check=True)
    if worktree.exists():
        subprocess.run(
            [*git, "worktree", "remove", "--force", str(worktree)], check=True
        )
    subprocess.run(
        [*git, "worktree", "add", "--detach", str(worktree), commit], check=True
    )

    previous = os.environ.get("SMITHY_PYTHON")
    os.environ["SMITHY_PYTHON"] = str(worktree)
    try:
        yield worktree
    finally:
        if previous is None:
            os.environ.pop("SMITHY_PYTHON")
        else:
            os.environ["SMITHY_PYTHON"] = previous
        subprocess.run(
            [*git, "worktree", "remove", "--force", str(worktree)], check=True
        )


def _smithy_python() -> Path:
    return Path(
        os.environ.get("SMITHY_PYTHON", REPO.parent / "smithy-python")
    ).resolve()


def load_services() -> list[Service]:
    return [_load_service(model) for model in sorted(MODELS.glob("*.json"))]


def _load_service(model: Path) -> Service:
    shapes = json.loads(model.read_text(encoding="utf-8"))["shapes"]
    services = [k for k, v in shapes.items() if v.get("type") == "service"]
    if len(services) != 1:
        sys.exit(
            f"expected exactly one service shape in {model.name}, found {services}"
        )
    shape_id = services[0]
    sdk_id = shapes[shape_id].get("traits", {}).get("aws.api#service", {}).get("sdkId")
    if not isinstance(sdk_id, str):
        sys.exit(f"{model.name}: {shape_id} has no aws.api#service sdkId")
    slug = _sdk_id_slug(sdk_id)
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        sys.exit(f"{model.name}: sdkId {sdk_id!r} does not form a valid package name")
    if slug != model.stem:
        sys.exit(f"{model.name}: sdkId {sdk_id!r} requires the name {slug}.json")
    return Service(model, shape_id, slug)


def _sdk_id_slug(sdk_id: str) -> str:
    # split() rather than replace(" ", "-"): a run of whitespace, or any at either
    # end, must not produce repeated or dangling hyphens.
    return "-".join(sdk_id.lower().split())


def _resolve_service(name: str) -> Service:
    key = name.strip().lower().replace("_", "-").removeprefix("aws-sdk-")
    model = MODELS / f"{key}.json"
    if model.is_file():
        return _load_service(model)
    available = ", ".join(sorted(p.stem for p in MODELS.glob("*.json")))
    sys.exit(f"no model for '{name}' in {MODELS}\navailable: {available}")


def _projection(service: Service) -> dict[str, object]:
    return {
        "plugins": {
            "python-client-codegen": {
                "service": service.shape_id,
                "module": _module(service.slug),
                "moduleVersion": _client_version(service.slug),
            }
        },
    }


def _module(slug: str) -> str:
    return "aws_sdk_" + slug.replace("-", "_")


def _package(slug: str) -> str:
    return f"aws-sdk-{slug}"


def _client_version(slug: str) -> str:
    pyproject = CLIENTS / _package(slug) / "pyproject.toml"
    if pyproject.exists():
        return _read_version(pyproject)
    # As in the release build: clients share major.minor, so a new one starts at .0.
    for existing in sorted(CLIENTS.glob("aws-sdk-*/pyproject.toml")):
        if existing.parent.name != META_PACKAGE:
            major, minor, _ = _read_version(existing).split(".")
            return f"{major}.{minor}.0"
    sys.exit("cannot determine a version for new client: no existing client has one")


def _read_version(pyproject: Path) -> str:
    with pyproject.open("rb") as f:
        return tomllib.load(f)["project"]["version"]


def _build(services: list[Service], gradle_args: list[str]) -> None:
    # Generated shape order depends on the loaded model set, so every build loads all
    # models, as the release build does; batch size then cannot affect output.
    build_config = {
        "version": "1.0",
        "imports": [str(MODELS)],
        "projections": {s.slug: _projection(s) for s in services},
    }
    build_file = CODEGEN_DIR / "smithy-build.json"
    build_file.write_text(json.dumps(build_config, indent=4) + "\n")
    slugs = ", ".join(s.slug for s in services)
    print(f"generating {len(services)} client(s): {slugs}")
    subprocess.run(
        [
            str(CODEGEN_DIR / "gradlew"),
            "-p",
            str(CODEGEN_DIR),
            *gradle_args,
            "clean",
            "build",
            "-q",
        ],
        check=True,
    )


def _install_client(slug: str, projection: Path | None = None) -> None:
    name = _package(slug)
    projection = projection or (
        CODEGEN_DIR
        / "build"
        / "smithyprojections"
        / PROJECT
        / slug
        / "python-client-codegen"
    )
    if not projection.is_dir():
        sys.exit(f"codegen produced no output at {projection}")
    _format(projection, projection / "pyproject.toml")
    generated = _relative_files(projection)
    _check_keep_untouched(name, generated)
    overlays = _overlay_files(name, generated)

    dest = CLIENTS / name
    _clear(dest)
    shutil.copytree(projection, dest, dirs_exist_ok=True)
    for rel in overlays:
        shutil.copyfile(OVERLAYS / name / rel, dest / rel)
    _add_shared_test_path(dest / "pyproject.toml")

    if name in CLIENTS_REQUIRING_BOTO3:
        services = ",".join(CLIENTS_REQUIRING_BOTO3[name])
        _uv_add(dest, "test", ["boto3", f"types-boto3-lite[{services}]"])
    for dependency in CLIENTS_REQUIRING_CLIENTS.get(name, []):
        _uv_add(dest, "test", ["--editable", f"../{dependency}"])
    print(f"wrote {dest}")


def _add_shared_test_path(pyproject: Path) -> None:
    text = pyproject.read_text()
    for section, line in SHARED_TEST_PATH:
        if section not in text:
            sys.exit(f"{pyproject}: codegen no longer emits {section}")
        text = text.replace(section, f"{section}{line}\n", 1)
    pyproject.write_text(text)


def _relative_files(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def _is_kept(rel: str) -> bool:
    return any(rel == k or rel.startswith(k + "/") for k in KEEP)


def _check_keep_untouched(name: str, generated: set[str]) -> None:
    clashes = sorted(rel for rel in generated if _is_kept(rel))
    if clashes:
        sys.exit(
            f"{name}: codegen now emits kept paths {clashes}; "
            "remove them from KEEP and move any hand edits to scripts/client-overlays"
        )


def _overlay_files(name: str, generated: set[str]) -> list[str]:
    root = OVERLAYS / name
    if not root.is_dir():
        return []
    overlays = sorted(_relative_files(root))
    stray = [rel for rel in overlays if rel not in generated]
    if stray:
        sys.exit(
            f"{name}: overlays {stray} do not replace any generated file; "
            "move them into the client and add them to KEEP"
        )
    return overlays


def _clear(dest: Path) -> None:
    if not dest.exists():
        return
    ignored = _ignored(dest)
    for path in sorted(dest.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        rel = path.relative_to(dest).as_posix()
        if (
            _is_kept(rel)
            or rel in ignored
            or any(rel.startswith(i + "/") for i in ignored)
        ):
            continue
        if path.is_dir() and not path.is_symlink():
            if not any(path.iterdir()):
                path.rmdir()
        else:
            path.unlink()


def _ignored(dest: Path) -> set[str]:
    # Gitignored files (venvs, lockfiles) are local state, not leftover codegen output.
    out = subprocess.run(
        [
            "git",
            "ls-files",
            "--others",
            "--ignored",
            "--exclude-standard",
            "--directory",
            "-z",
            ".",
        ],
        cwd=dest,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return {p.rstrip("/") for p in out.split("\0") if p}


def _uv_add(client: Path, group: str, deps: list[str]) -> None:
    subprocess.run(
        ["uv", "add", "--group", group, "--frozen", *deps], cwd=client, check=True
    )


def _format(root: Path, config: Path) -> None:
    # The generator only formats when ruff is on gradle's PATH, which it usually is not.
    smithy_python = _smithy_python()
    if not (smithy_python / "pyproject.toml").exists():
        print(f"skipping ruff: no smithy-python checkout at {smithy_python}")
        return
    cfg = ["--config", str(config)]
    for cmd in (
        ["uv", "run", "ruff", "check", str(root), "--fix", *cfg],
        ["uv", "run", "ruff", "format", str(root), *cfg],
    ):
        subprocess.run(cmd, cwd=smithy_python, check=True)


if __name__ == "__main__":
    main()
