"""
Generate one Zensical project of the API reference.

The API reference is a hub site plus one site per client. Each is its own
Zensical project, configured from zensical.template.toml:

    generate_doc_project.py client clients/aws-sdk-s3 PROJECT_DIR [--sidebar FILE]
    generate_doc_project.py hub PROJECT_DIR clients/aws-sdk-s3 clients/aws-sdk-ec2

A project is a zensical.toml and its docs directory, and `zensical build` writes
its site to PROJECT_DIR/site. The hub is published at SITE_URL and each client at
SITE_URL/clients/<name>/. The sites link to each other by relative URL, so the
reference works wherever it's served. Every site's sidebar lists the clients:
the hub's are those it's given, and a client's are those in the --sidebar file
that write_clients() writes.
"""

import argparse
import json
import logging
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from string import Template

from generate_doc_stubs import BASE_PACKAGES, DocStubGenerator, read_sdk_id

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s - %(name)s - %(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("generate_doc_project")

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent.parent
DOCS_DIR = REPO_ROOT / "docs"
TEMPLATE = SCRIPTS_DIR / "zensical.template.toml"

SITE_URL = "https://docs.aws.amazon.com/sdk-for-python/v4/reference/"
SITE_NAME = "AWS SDK for Python v4"
# The hub's root, relative to a client site's root, clients/<name>/.
HUB_FROM_CLIENT = "../../"
# The theme settings in the template refer to these, so every project has them.
SHARED_DOCS = ("assets", "stylesheets")
# OverloadDocstrings must run first: it copies the description from an overload
# that MergedOperationSignature replaces.
GRIFFE_EXTENSIONS = [
    f"{SCRIPTS_DIR / 'griffe_extensions.py'}:{name}"
    for name in ("OverloadDocstrings", "MergedOperationSignature", "ClientConstructors")
]
# The Popular tab of the Available Clients page lists those in the build, in order.
POPULAR_CLIENTS = (
    "s3",
    "ec2",
    "dynamodb",
    "rds",
    "iam",
    "bedrock-runtime",
)
# Marks the popular clients in the sidebar, which lists them first.
POPULAR_MARK = "⭑"


@dataclass(frozen=True)
class Client:
    """A client package and where its site lives."""

    name: str  # URL segment, e.g. "s3"
    package_name: str  # e.g. "aws-sdk-s3"
    service_name: str  # The Smithy sdkId, e.g. "S3"
    source_dir: Path  # e.g. clients/aws-sdk-s3/src

    @property
    def package_dir(self) -> Path:
        return self.source_dir / self.package_name.replace("-", "_")

    @property
    def url(self) -> str:
        """Return the client's site, relative to the hub's root."""
        return f"clients/{self.name}/"

    @classmethod
    def from_dir(cls, client_dir: Path) -> "Client | None":
        """Read a client from its directory, or None if it isn't a service client."""
        client_dir = client_dir.resolve()
        source_dir = client_dir / "src"
        package_name = client_dir.name
        service_name = read_sdk_id(source_dir / package_name.replace("-", "_"))
        if service_name is None:
            return None
        return cls(
            name=package_name.removeprefix("aws-sdk-"),
            package_name=package_name,
            service_name=service_name,
            source_dir=source_dir,
        )


def write_clients(clients: list[Client], path: Path) -> None:
    """Write the clients for a client project's --sidebar file."""
    path.write_text(
        json.dumps(
            [
                {**vars(client), "source_dir": str(client.source_dir)}
                for client in clients
            ]
        )
    )


def read_clients(path: Path) -> list[Client]:
    """Read the clients that write_clients() wrote."""
    return [
        Client(**{**item, "source_dir": Path(item["source_dir"])})
        for item in json.loads(path.read_text())
    ]


def generate_client_project(
    client: Client, project_dir: Path, sidebar: list[Client] | None = None
) -> bool:
    """Generate the project for one client's site.

    Its sidebar lists the given clients, and always the client itself.
    """
    logger.info(f"Generating the {client.name} project")
    docs_dir = project_dir / "docs"
    generator = DocStubGenerator(client.package_dir, docs_dir, client.service_name)
    if not generator.generate():
        return False
    for name in SHARED_DOCS:
        shutil.copytree(DOCS_DIR / name, docs_dir / name)
    _write_config(
        project_dir,
        site_url=SITE_URL + client.url,
        # The hub's pages, and this client among the others. Its own pages stay
        # out of the sidebar, which would otherwise list thousands.
        nav=[
            {"Overview": HUB_FROM_CLIENT},
            {"Contributing": f"{HUB_FROM_CLIENT}contributing/"},
            _clients_section(
                [c for c in sidebar or [] if c.name != client.name] + [client],
                hub=HUB_FROM_CLIENT,
                current=client,
            ),
        ],
        hub=HUB_FROM_CLIENT,
        service=client.service_name,
        python_paths=[client.source_dir],
    )
    return True


def generate_hub_project(clients: list[Client], project_dir: Path) -> None:
    """Generate the project for the hub, which lists the given clients."""
    logger.info("Generating the hub project")
    clients = sorted(clients, key=lambda c: c.service_name.lower())
    docs_dir = project_dir / "docs"
    shutil.copytree(DOCS_DIR, docs_dir)
    index = docs_dir / "clients" / "index.md"
    index.parent.mkdir()
    index.write_text(_clients_index(clients))
    _write_config(
        project_dir,
        site_url=SITE_URL,
        nav=[
            {"Overview": "index.md"},
            {"Contributing": "contributing.md"},
            _clients_section(clients, hub="", index="clients/index.md"),
        ],
        hub="./",
        service="",
        python_paths=[],
    )
    logger.info(f"Generated the hub, listing {len(clients)} clients")


def _popular(clients: list[Client]) -> list[Client]:
    """Return the popular clients among these, in POPULAR_CLIENTS order."""
    by_name = {c.name: c for c in clients}
    return [by_name[name] for name in POPULAR_CLIENTS if name in by_name]


def _clients_section(
    clients: list[Client],
    hub: str,
    index: str | None = None,
    current: Client | None = None,
) -> dict:
    """Return the sidebar's Available Clients section, which lists the clients.

    The popular clients come first, starred, then the rest by service name. Each
    links to its site by URL, prefixed with hub, the hub's root relative to this
    site's root. The current client is instead a section holding only its index
    page, which keeps the page in the navigation, where its previous and next
    links come from, without making it Available Clients' own page. Only the hub
    passes index, the section's page, since it must be a page of this site.
    """
    popular = _popular(clients)
    rest = sorted(
        (c for c in clients if c.name not in POPULAR_CLIENTS),
        key=lambda c: c.service_name.lower(),
    )
    entries = [
        {
            f"{POPULAR_MARK} {c.service_name}" if c in popular else c.service_name: (
                ["index.md"] if current and c.name == current.name else hub + c.url
            )
        }
        for c in popular + rest
    ]
    return {"Available Clients": [*([index] if index else []), *entries]}


def _clients_index(clients: list[Client]) -> str:
    """Return the Available Clients page.

    Its tabs list the popular clients, every client, and then the clients by first
    letter. The clients are sorted by service name.
    """
    tabs = {"Popular": _popular(clients), "All": clients}
    for client in clients:
        tabs.setdefault(client.service_name[0].upper(), []).append(client)

    lines = [
        "# Available Clients",
        "",
        "Each client has its own package and its own documentation. Select a",
        "service to see how to install its client and browse its reference.",
        "",
    ]
    for label, tab in tabs.items():
        if not tab:
            continue
        lines.extend(
            [
                f'=== "{label}"',
                "",
                "    | Service | Package Name |",
                "    |----------|--------------|",
            ]
        )
        # Each client is its own site, so it's linked by URL rather than by page.
        lines.extend(
            f"    | **[{c.service_name}]({c.name}/)** | `{c.package_name}` |"
            for c in tab
        )
        lines.append("")
    return "\n".join(lines)


def _write_config(
    project_dir: Path,
    site_url: str,
    nav: list,
    hub: str,
    service: str,
    python_paths: list[Path],
) -> None:
    """Write the project's zensical.toml from the template."""
    year = datetime.now(timezone.utc).year
    values = {
        "site_name": SITE_NAME,
        "site_url": site_url,
        "copyright": f"&copy; {year}, Amazon Web Services, Inc. or its affiliates. "
        "All rights reserved.",
        "nav": nav,
        "hub": hub,
        "service": service,
        "custom_dir": str(REPO_ROOT / "overrides"),
        "repo_root": str(REPO_ROOT),
        "python_paths": [str(path) for path in python_paths]
        + [str(REPO_ROOT / "packages" / "*" / "src")],
        "griffe_extensions": GRIFFE_EXTENSIONS,
        "preload_modules": list(BASE_PACKAGES),
    }
    config = Template(TEMPLATE.read_text()).substitute(
        {key: _toml(value) for key, value in values.items()}
    )
    (project_dir / "zensical.toml").write_text(config)


def _toml(value: object, indent: str = "") -> str:
    """Format strings, lists, and single-line tables as a TOML value.

    JSON strings are valid TOML basic strings. A list of tables puts one table
    per line, so the generated nav stays readable.
    """
    if isinstance(value, dict):
        items = ", ".join(f"{_toml(k)} = {_toml(v, indent)}" for k, v in value.items())
        return f"{{ {items} }}"
    if isinstance(value, list):
        if not any(isinstance(item, dict) for item in value):
            return f"[{', '.join(_toml(item) for item in value)}]"
        lines = "".join(f"\n{indent}  {_toml(item, indent + '  ')}," for item in value)
        return f"[{lines}\n{indent}]"
    if isinstance(value, str):
        return json.dumps(value)
    raise TypeError(f"Unsupported TOML value: {value!r}")


def main() -> int:
    """Main entry point for generating one Zensical project."""
    parser = argparse.ArgumentParser(
        description="Generate a Zensical project of the API reference."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    client_parser = commands.add_parser("client", help="A client's site")
    client_parser.add_argument("client_dir", type=Path, help="e.g. clients/aws-sdk-s3")
    client_parser.add_argument("project_dir", type=Path)
    client_parser.add_argument(
        "--sidebar",
        type=Path,
        help="The clients to list in the sidebar, as written by write_clients()",
    )
    hub_parser = commands.add_parser("hub", help="The hub that lists the clients")
    hub_parser.add_argument("project_dir", type=Path)
    hub_parser.add_argument("client_dirs", type=Path, nargs="*")
    args = parser.parse_args()

    if args.project_dir.exists():
        logger.error(f"Project directory already exists: {args.project_dir}")
        return 1
    try:
        if args.command == "hub":
            clients = [c for path in args.client_dirs if (c := Client.from_dir(path))]
            if len(clients) != len(args.client_dirs):
                logger.error("Every client directory must hold a service client")
                return 1
            generate_hub_project(clients, args.project_dir)
            return 0
        client = Client.from_dir(args.client_dir)
        if client is None:
            logger.error(f"Not a service client: {args.client_dir}")
            return 1
        sidebar = read_clients(args.sidebar) if args.sidebar else None
        return 0 if generate_client_project(client, args.project_dir, sidebar) else 1
    except Exception as e:
        logger.error(f"Unexpected error generating project: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
