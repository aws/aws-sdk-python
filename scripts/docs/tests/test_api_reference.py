"""Regression checks for documentation of the generated clients."""

import json
import re
import subprocess
import sys
import tomllib
from collections.abc import Callable, Iterator
from html import unescape
from pathlib import Path

import griffe
import pytest
from griffe import ParameterKind
from markdown import Markdown
from mkdocstrings_handlers.python import PythonConfig, PythonHandler

from scripts.docs.generate_doc_stubs import (
    DocStubGenerator,
    StreamType,
    TypeInfo,
    with_dictionaries,
)
from scripts.docs.griffe_extensions import MergedOperationSignature, OverloadDocstrings

REPO_ROOT = Path(__file__).resolve().parents[3]
GENERATE_PROJECT = REPO_ROOT / "scripts" / "docs" / "generate_doc_project.py"


def client_dir(service: str) -> Path:
    return (
        REPO_ROOT
        / "clients"
        / f"aws-sdk-{service}"
        / "src"
        / f"aws_sdk_{service.replace('-', '_')}"
    )


def generate_project(*args: object) -> None:
    """Run generate_doc_project.py, which imports its sibling scripts."""
    subprocess.run([sys.executable, GENERATE_PROJECT, *map(str, args)], check=True)


def text_of(html: str) -> str:
    """Return rendered HTML as plain text, without highlight markup."""
    return unescape(re.sub(r"<[^>]+>", "", html))


def rendered_signatures(html: str, name: str) -> list[str]:
    """Return the signatures rendered for a function."""
    signatures = re.findall(rf"{name}\(.*?\) ->", text_of(html), re.S)
    return [re.sub(r"\s+", " ", signature) for signature in signatures]


def write_client_package(root: Path, sync_client: str, async_client: str) -> Path:
    """Write a minimal dual-mode client package with the given client bodies."""
    package = root / "aws_sdk_fake"
    (package / "aio").mkdir(parents=True)
    (package / "__init__.py").write_text("")
    (package / "aio" / "__init__.py").write_text("")
    (package / "models.py").write_text(
        "from dataclasses import dataclass\n"
        "from typing import TypedDict\n"
        "@dataclass\n"
        "class PingInput: ...\n"
        "class PingInputDict(TypedDict): ...\n"
        "class OtherInputDict(TypedDict): ...\n"
        "@dataclass\n"
        "class PingOutput: ...\n"
        "@dataclass\n"
        "class OtherOutput: ...\n"
    )
    config = (
        "from collections.abc import Callable\n"
        "from typing import TypeAlias\n"
        "class {prefix}FakeConfig: ...\n"
        "Plugin: TypeAlias = Callable[[{prefix}FakeConfig], None]\n"
    )
    (package / "config.py").write_text(config.format(prefix=""))
    (package / "aio" / "config.py").write_text(config.format(prefix="Async"))
    models = "PingInput, PingInputDict, OtherInputDict, PingOutput, OtherOutput"
    # Like generated clients, they inherit from smithy's base clients.
    (package / "client.py").write_text(
        "from smithy_aws_core.client import AwsClient\n"
        "from smithy_core.eventstream import OutputEventStream\n"
        f"from .models import {models}\n"
        f"class FakeClient(AwsClient[object]):\n{sync_client}"
    )
    (package / "aio" / "client.py").write_text(
        "from smithy_aws_core.aio.client import AsyncAwsClient\n"
        "from smithy_core.aio.eventstream import AsyncOutputEventStream\n"
        f"from ..models import {models}\n"
        f"class AsyncFakeClient(AsyncAwsClient[object]):\n{async_client}"
    )
    return package


@pytest.mark.parametrize(
    ("service", "operation_name", "stream_type", "dictionary_count"),
    [
        ("dynamodb", "list_tables", None, 1),
        ("ec2", "describe_instances", None, 1),
        ("sts", "assume_role", None, 1),
        ("s3", "put_object", None, 2),
        ("lambda", "invoke_async", None, 2),
        ("lex-runtime-v2", "recognize_utterance", None, 2),
        ("bedrock-runtime", "converse_stream", StreamType.OUTPUT, 1),
        ("transcribe-streaming", "start_stream_transcription", StreamType.DUPLEX, 1),
    ],
)
def test_operation_inputs_and_streams(
    tmp_path: Path,
    service: str,
    operation_name: str,
    stream_type: StreamType | None,
    dictionary_count: int,
) -> None:
    generator = DocStubGenerator(client_dir(service), tmp_path)
    client = generator._analyze_client_package(generator.client_dir.name)
    operation = next(op for op in client.operations if op.name == operation_name)
    assert len(operation.input_dicts) == dictionary_count
    assert operation.input_dicts[0].name == f"{operation.input.name}Dict"
    assert operation.input.module_path.startswith(f"{client.package_name}.models.")
    assert operation.stream_type == stream_type
    generator._generate_operation_stubs([operation])
    page = (tmp_path / "operations" / f"{operation_name}.md").read_text()
    # Symbol pages aren't in the navigation, so they carry the theme's path markup.
    assert page.startswith('<nav class="md-path" aria-label="Navigation" markdown>\n')
    assert (
        '[<span class="md-ellipsis">Operations</span>](../index.md#operations)'
        "{ .md-path__link }"
    ) in page
    assert f"::: {operation.module_path}" in page
    if stream_type is StreamType.DUPLEX:
        # Bidirectional streams are only available on the async client.
        assert operation.sync_module_path is None
        assert '!!! info "Async only"' in page
        assert "uses a bidirectional event stream" in page
        assert '=== "Sync"' not in page
    else:
        assert operation.sync_module_path == operation.module_path.replace(
            ".aio.client.Async", ".client."
        )
        assert (
            page.index('=== "Sync"')
            < page.index(f"    ::: {operation.sync_module_path}")
            < page.index('=== "Async"')
            < page.index(f"    ::: {operation.module_path}")
            < page.index("## Input")
        )
    # The dictionaries and the model share their fields, so they are tabs, and
    # the Dictionary tab, first, holds every dictionary the operation accepts.
    assert "### Dictionaries" not in page
    assert "### Model" not in page
    input_section = page[page.index("## Input") : page.index("## Output")]
    dictionary_tab = input_section.index('=== "Dictionary"')
    model_tab = input_section.index('=== "Model"')
    for dictionary in operation.input_dicts:
        assert (
            dictionary_tab
            < input_section.index(f"    ::: {dictionary.module_path}\n")
            < model_tab
        )
    assert model_tab < input_section.index(f"    ::: {operation.input.module_path}\n")
    assert (
        "Pass the input as keyword arguments, a positional dictionary, or a "
        "positional model object."
    ) in page
    if stream_type is StreamType.OUTPUT:
        # The sync client returns the sync twin of the async output stream.
        assert (
            "This operation returns an `AsyncOutputEventStream` for server-to-client "
            "streaming, or an `OutputEventStream` on the sync client."
        ) in page
    for name in (operation.event_input_type, operation.event_output_type):
        if name:
            assert any(union.name == name for union in client.models.unions)


def test_index_documents_both_client_modes(tmp_path: Path) -> None:
    generator = DocStubGenerator(client_dir("bedrock-runtime"), tmp_path)
    client = generator._analyze_client_package("aws_sdk_bedrock_runtime")
    generator._generate_index(client)
    index = (tmp_path / "index.md").read_text()

    client_section = index.split("## Clients")[1].split("## Configuration")[0]
    config_section = index.split("## Configuration")[1].split("## Operations")[0]
    for section, sync_path, async_path in [
        (
            client_section,
            client.sync.client.module_path,
            client.async_.client.module_path,
        ),
        (
            config_section,
            client.sync.config.module_path,
            client.async_.config.module_path,
        ),
    ]:
        assert (
            section.index('=== "Sync"')
            < section.index(f"    ::: {sync_path}")
            < section.index('=== "Async"')
            < section.index(f"    ::: {async_path}")
        )
    assert client.sync.client.module_path.endswith(".client.BedrockRuntimeClient")
    assert client.async_.config.module_path.endswith(
        ".aio.config.AsyncBedrockRuntimeConfig"
    )
    assert "merge_init_into_class: true" in client_section
    assert "inherited_members: false" in client_section
    # Clients inherit close() from smithy-core, and each mode documents its own.
    for mode in (client.sync, client.async_):
        assert [m.name for m in mode.client_methods] == ["close"]
        assert f"    ::: {mode.client.module_path}.close" in client_section
    assert "merge_init_into_class" not in config_section
    # Both modes export a Plugin alias, so the table of contents tells them apart.
    assert 'toc_label: "Plugin (Sync)"' in config_section
    assert 'toc_label: "Plugin (Async)"' in config_section

    assert (
        "Operations that use bidirectional event streams are available only on "
        "`AsyncBedrockRuntimeClient`"
    ) in client_section
    assert "under [Operations](#operations)" in client_section
    names = generator._index_sections(client)[0].links
    assert (
        "[`invoke_model_with_bidirectional_stream`]"
        "(operations/invoke_model_with_bidirectional_stream.md) "
        '<span class="mode-badge">Async only</span>'
    ) in names
    # Output streams are on both clients, so they carry no badge.
    assert "[`converse_stream`](operations/converse_stream.md)" in names
    assert "[`converse`](operations/converse.md)" in names

    # Bidirectional streams need the CRT transport, so installation covers it.
    installation = index.split("## Installation")[1].split("## Clients")[0]
    assert "\n### Bidirectional streaming\n" in installation
    assert (
        "[AWS Common Runtime (CRT)]"
        "(https://docs.aws.amazon.com/sdkref/latest/guide/common-runtime.html)"
    ) in installation
    assert 'python -m pip install "aws-sdk-bedrock-runtime[awscrt]"' in installation
    assert "pass an `AWSCRTHTTPClient` instance as the transport" in installation

    sts = DocStubGenerator(client_dir("sts"), tmp_path / "sts")
    sts._generate_index(sts._analyze_client_package("aws_sdk_sts"))
    sts_index = (tmp_path / "sts" / "index.md").read_text()
    assert "available only on" not in sts_index
    assert "Bidirectional streaming" not in sts_index
    # Categories without symbols get no section, so STS has no paginators or unions.
    assert re.findall(r"^## (.+)", sts_index, re.M) == [
        "Installation",
        "Clients",
        "Configuration",
        "Operations",
        "Structures",
        "Errors",
        "Enums",
    ]


def test_paginators_and_waiters_have_their_own_sections(tmp_path: Path) -> None:
    generator = DocStubGenerator(client_dir("s3"), tmp_path)
    client = generator._analyze_client_package("aws_sdk_s3")
    operation_names = {op.name for op in client.operations}
    assert not any(
        name.startswith(("paginate_", "wait_until_")) for name in operation_names
    )
    paginators = {p.name: p for p in client.paginators}
    waiters = {w.name: w for w in client.waiters}
    assert paginators["paginate_list_objects_v2"].operation == "list_objects_v2"
    # A waiter's name doesn't name its operation; its input does.
    assert waiters["wait_until_object_exists"].operation == "head_object"
    assert (
        waiters["wait_until_object_exists"].sync_module_path
        == "aws_sdk_s3.client.S3Client.wait_until_object_exists"
    )
    assert generator._generate_client_docs(client)

    # Each category is a section of the index, after the clients' configuration.
    index = (tmp_path / "index.md").read_text()
    assert re.findall(r"^## (.+)", index, re.M) == [
        "Installation",
        "Clients",
        "Configuration",
        "Operations",
        "Paginators",
        "Waiters",
        "Structures",
        "Errors",
        "Unions",
        "Enums",
    ]
    assert not (tmp_path / "operations" / "index.md").exists()
    assert "\n- [`NoSuchKey`](errors/NoSuchKey.md)\n" in index
    assert (tmp_path / "errors" / "NoSuchKey.md").is_file()
    operations = index.split("## Operations")[1].split("## Paginators")[0]
    assert "paginate_" not in operations and "wait_until_" not in operations
    assert (
        "\n- [`paginate_list_objects_v2`](paginators/paginate_list_objects_v2.md)\n"
        in index
    )
    assert (
        "\n- [`wait_until_object_exists`](waiters/wait_until_object_exists.md)\n"
        in index
    )
    # A symbol's page links to its client and its section of the index.
    page = (tmp_path / "waiters" / "wait_until_object_exists.md").read_text()
    assert '[<span class="md-ellipsis">S3</span>](../index.md)' in page
    assert '[<span class="md-ellipsis">Waiters</span>](../index.md#waiters)' in page
    assert 'aria-current="page"' not in page
    assert (
        "Takes the same input as [`head_object`](../operations/head_object.md)." in page
    )
    # Return types differ by mode, so each mode has its own tab.
    assert (
        page.index('=== "Sync"')
        < page.index("    ::: aws_sdk_s3.client.S3Client.wait_until_object_exists")
        < page.index('=== "Async"')
        < page.index(
            "    ::: aws_sdk_s3.aio.client.AsyncS3Client.wait_until_object_exists"
        )
    )
    assert (tmp_path / "paginators" / "paginate_list_objects_v2.md").is_file()


def test_dictionaries_only_the_async_client_accepts_are_named(tmp_path: Path) -> None:
    generator = DocStubGenerator(client_dir("s3"), tmp_path)
    client = generator._analyze_client_package("aws_sdk_s3")
    operations = {op.name: op for op in client.operations}
    put_object, get_object = operations["put_object"], operations["get_object"]
    assert [d.name for d in put_object.async_only_input_dicts] == [
        "AsyncPutObjectInputDict"
    ]
    assert get_object.async_only_input_dicts == []

    generator._generate_operation_stubs([put_object, get_object])
    put_page = (tmp_path / "operations" / "put_object.md").read_text()
    assert (
        "Both clients accept `PutObjectInputDict`. Only the asynchronous client "
        "accepts `AsyncPutObjectInputDict`."
    ) in put_page
    get_page = (tmp_path / "operations" / "get_object.md").read_text()
    assert "Only the asynchronous client accepts" not in get_page


ASYNC_PING = (
    "    async def ping(self, input: PingInput | PingInputDict) -> PingOutput: ...\n"
)


@pytest.mark.parametrize(
    ("sync_client", "error"),
    [
        (
            "    def ping(self, input: PingInput | PingInputDict) -> OtherOutput: ...\n",
            "sync and async return types differ",
        ),
        (
            "    def ping(self, input: PingInput | OtherInputDict) -> PingOutput: ...\n",
            "not a subset of the async input types",
        ),
        (
            "    def pong(self, input: PingInput | PingInputDict) -> PingOutput: ...\n",
            "Operations missing from AsyncFakeClient: pong",
        ),
        (
            "    def ping(self, input: PingInput | PingInputDict) -> PingOutput: ...\n"
            "    def paginate_ping(self, input: PingInput) -> object: ...\n",
            "paginate_\\* methods differ between FakeClient and AsyncFakeClient: "
            "paginate_ping",
        ),
    ],
)
def test_sync_operations_must_match_their_async_counterparts(
    tmp_path: Path, sync_client: str, error: str
) -> None:
    """Both clients share one page per operation, so their types must agree."""
    package = write_client_package(tmp_path, sync_client, ASYNC_PING)
    generator = DocStubGenerator(package, tmp_path / "docs")
    with pytest.raises(ValueError, match=error):
        generator._analyze_client_package(package.name)


@pytest.mark.parametrize(
    ("sync_output", "matches"),
    [
        ("OutputEventStream[PingOutput]", True),
        ("OutputEventStream[OtherOutput]", False),
    ],
)
def test_sync_output_streams_match_their_async_twin(
    tmp_path: Path, sync_output: str, matches: bool
) -> None:
    """A sync output stream matches the async one when their type arguments do."""
    signature = "def ping(self, input: PingInput | PingInputDict) -> {}: ...\n"
    package = write_client_package(
        tmp_path,
        "    " + signature.format(sync_output),
        "    async " + signature.format("AsyncOutputEventStream[PingOutput]"),
    )
    generator = DocStubGenerator(package, tmp_path / "docs")
    if not matches:
        with pytest.raises(ValueError, match="sync and async return types differ"):
            generator._analyze_client_package(package.name)
        return
    [operation] = generator._analyze_client_package(package.name).operations
    assert operation.stream_type is StreamType.OUTPUT
    assert operation.sync_module_path == "aws_sdk_fake.client.FakeClient.ping"


def test_matching_sync_operation_is_documented(tmp_path: Path) -> None:
    sync_ping = (
        "    def ping(self, input: PingInput | PingInputDict) -> PingOutput: ...\n"
    )
    package = write_client_package(tmp_path, sync_ping, ASYNC_PING)
    generator = DocStubGenerator(package, tmp_path / "docs")
    client = generator._analyze_client_package(package.name)
    [operation] = client.operations
    assert operation.sync_module_path == "aws_sdk_fake.client.FakeClient.ping"
    assert operation.module_path == "aws_sdk_fake.aio.client.AsyncFakeClient.ping"
    assert operation.async_only_input_dicts == []


def test_union_with_aliased_typing_union_is_documented(tmp_path: Path) -> None:
    """A model named Union makes the generated stubs import typing.Union as _Union."""
    sync_ping = (
        "    def ping(self, input: PingInput | PingInputDict) -> PingOutput: ...\n"
    )
    package = write_client_package(tmp_path, sync_ping, ASYNC_PING)
    models = package / "models.py"
    models.write_text(
        models.read_text().replace(
            "from typing import TypedDict\n",
            "from typing import TypedDict, Union as _Union\n",
        )
        + "@dataclass\n"
        "class ChoiceA: ...\n"
        "@dataclass\n"
        "class ChoiceB: ...\n"
        "Choice = _Union[ChoiceA | ChoiceB]\n"
        "@dataclass\n"
        "class Union: ...\n"
    )
    generator = DocStubGenerator(package, tmp_path / "docs")
    client = generator._analyze_client_package(package.name)
    [union] = client.models.unions
    assert union.name == "Choice"
    assert [member.name for member in union.members] == ["ChoiceA", "ChoiceB"]
    structures = {model.name for model in client.models.structures}
    assert "Union" in structures
    assert not structures & {"ChoiceA", "ChoiceB"}


def test_partitioned_models_keep_public_paths_and_complete_links(
    tmp_path: Path,
) -> None:
    generator = DocStubGenerator(client_dir("dynamodb"), tmp_path)
    assert generator.service_name == "DynamoDB"
    client = generator._analyze_client_package("aws_sdk_dynamodb")
    assert any(model.name == "TableDescription" for model in client.models.structures)
    assert any(
        model.name == "AttributeDefinitionDict" for model in client.models.dictionaries
    )
    assert any(
        model.name == "ResourceNotFoundException" for model in client.models.errors
    )
    assert any(model.name == "TableStatus" for model in client.models.enums)
    union = next(
        union for union in client.models.unions if union.name == "AttributeValueDict"
    )
    assert any(member.name == "AttributeValueSDict" for member in union.members)
    assert generator._generate_client_docs(client)

    pages = list(tmp_path.rglob("*.md"))
    for page in pages:
        text = page.read_text()
        assert "._private." not in text
        for reference in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
            assert (page.parent / reference).is_file(), (page, reference)
    # Operation inputs and outputs are on their operation's page.
    index = (tmp_path / "index.md").read_text()
    structures = index.split("## Structures")[1].split("## Errors")[0]
    assert "ListTablesInput" not in structures
    assert "TypedDict" not in structures
    # Structures are listed by model; each page has its dictionary form too.
    assert (
        "\n- [`AttributeDefinition`](structures/AttributeDefinition.md)\n"
    ) in structures
    assert "AttributeDefinitionDict" not in structures
    # A model's page has its dictionary form, so dictionaries have no pages.
    assert not (tmp_path / "dictionaries").exists()
    model_page = (tmp_path / "structures" / "AttributeDefinition.md").read_text()
    assert (
        model_page.index('=== "Dictionary"')
        < model_page.index("    ::: aws_sdk_dynamodb.models.AttributeDefinitionDict\n")
        < model_page.index('=== "Model"')
        < model_page.index("    ::: aws_sdk_dynamodb.models.AttributeDefinition\n")
    )
    # Unions are listed the same way.
    unions = index.split("## Unions")[1].split("## Enums")[0]
    assert "\n- [`AttributeValue`](unions/AttributeValue.md)\n" in unions
    assert "AttributeValueDict" not in unions
    assert not (tmp_path / "unions" / "AttributeValueDict.md").exists()
    union_page = (tmp_path / "unions" / "AttributeValue.md").read_text()
    assert "    ::: aws_sdk_dynamodb.models.AttributeValueDict\n" in union_page
    assert "    ::: aws_sdk_dynamodb.models.AttributeValueSDict\n" in union_page


def test_a_dictionary_without_a_listed_model_stands_alone() -> None:
    model, dictionary, orphan = (
        TypeInfo(name, f"models.{name}") for name in ("A", "ADict", "BDict")
    )
    # BDict's model is, say, an operation's output, which isn't a listed model.
    assert with_dictionaries([model], [dictionary, orphan]) == [
        (model, dictionary),
        (orphan, None),
    ]


def test_generator_uses_supplied_sources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An installed package must not shadow the requested client checkout."""
    stale_package = tmp_path / "installed" / "aws_sdk_sts"
    stale_package.mkdir(parents=True)
    (stale_package / "__init__.py").write_text(
        '"""An old installed client without aio."""'
    )
    monkeypatch.syspath_prepend(str(stale_package.parent))
    generator = DocStubGenerator(client_dir("sts"), tmp_path / "docs")
    assert generator.generate()
    assert (tmp_path / "docs" / "operations" / "assume_role.md").is_file()


def test_client_project_documents_only_its_client(tmp_path: Path) -> None:
    project = tmp_path / "sts"
    # As build_docs.py writes it.
    sidebar = tmp_path / "clients.json"
    sidebar.write_text(
        json.dumps(
            [
                {
                    "name": name,
                    "package_name": f"aws-sdk-{name}",
                    "service_name": service_name,
                    "source_dir": str(
                        REPO_ROOT / "clients" / f"aws-sdk-{name}" / "src"
                    ),
                }
                for name, service_name in [("sso", "SSO"), ("s3", "S3")]
            ]
        )
    )
    generate_project(
        "client", REPO_ROOT / "clients" / "aws-sdk-sts", project, "--sidebar", sidebar
    )
    config = tomllib.loads((project / "zensical.toml").read_text())["project"]
    assert config["site_name"] == "AWS SDK for Python v4"
    assert config["site_url"].endswith("/sdk-for-python/v4/reference/clients/sts/")
    # The logo and the reader's preferences use the hub, by relative URL.
    assert config["extra"]["homepage"] == "../../"
    assert config["extra"]["hub"] == "../../"
    assert "scope" not in config["extra"]
    assert config["extra"]["service"] == "STS"
    # The sidebar links to the hub's pages and the other clients by URL, and
    # lists the client's own index page among them.
    assert config["nav"] == [
        {"Overview": "../../"},
        {"Contributing": "../../contributing/"},
        {
            "Available Clients": [
                {"S3": "../../clients/s3/"},
                {"SSO": "../../clients/sso/"},
                {"STS": ["index.md"]},
            ]
        },
    ]
    paths = config["plugins"]["mkdocstrings"]["handlers"]["python"]["paths"]
    assert paths == [
        str(REPO_ROOT / "clients" / "aws-sdk-sts" / "src"),
        str(REPO_ROOT / "packages" / "*" / "src"),
    ]
    for setting in config["extra_css"] + [config["theme"]["logo"]]:
        assert (project / "docs" / setting).is_file()
    assert (project / "docs" / "index.md").read_text().startswith("# STS")


def test_hub_project_lists_only_the_given_clients(tmp_path: Path) -> None:
    project = tmp_path / "hub"
    clients = [
        REPO_ROOT / "clients" / f"aws-sdk-{name}" for name in ("sso", "s3", "ec2")
    ]
    generate_project("hub", project, *clients)
    config = tomllib.loads((project / "zensical.toml").read_text())["project"]
    assert config["site_name"] == "AWS SDK for Python v4"
    assert (
        config["site_url"] == "https://docs.aws.amazon.com/sdk-for-python/v4/reference/"
    )
    assert config["extra"]["hub"] == "./"
    assert config["extra"]["service"] == ""
    assert config["nav"] == [
        {"Overview": "index.md"},
        {"Contributing": "contributing.md"},
        {
            "Available Clients": [
                # The popular clients come first, in POPULAR_CLIENTS order.
                "clients/index.md",
                {"S3": "clients/s3/"},
                {"EC2": "clients/ec2/"},
                {"SSO": "clients/sso/"},
            ]
        },
    ]
    index = (project / "docs" / "clients" / "index.md").read_text()
    # Each client is its own site, so it's linked by URL rather than by page.
    tabs = {
        label: re.findall(r"\]\(([^)]+)\)", tab)
        for label, tab in re.findall(r'=== "(.+)"\n((?:\n|    .*\n)*)', index)
    }
    # All lists the popular clients first; the letter tabs sort by name.
    assert tabs == {
        "All": ["s3/", "ec2/", "sso/"],
        "E": ["ec2/"],
        "S": ["s3/", "sso/"],
    }
    # Every tab stars the popular clients.
    starred = re.findall(r"\]\(([^)]+)\)\*\*<span class=\"popular-mark\"", index)
    assert starred == ["s3/", "ec2/", "ec2/", "s3/"]
    with pytest.raises(subprocess.CalledProcessError):
        generate_project("hub", project, *clients)  # Never into an existing project


@pytest.fixture(scope="module")
def render(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Callable[..., str]]:
    """Render an object with a client site's mkdocstrings options plus overrides."""
    project = tmp_path_factory.mktemp("projects") / "dynamodb"
    generate_project("client", REPO_ROOT / "clients" / "aws-sdk-dynamodb", project)
    config = tomllib.loads((project / "zensical.toml").read_text())["project"]
    python_config = config["plugins"]["mkdocstrings"]["handlers"]["python"]
    handler = PythonHandler(
        config=PythonConfig.from_data(paths=python_config["paths"]),
        base_dir=project,
        theme="material",
        custom_templates=None,
        mdx=["pymdownx.highlight", "toc"],
        mdx_config={},
    )
    handler._update_env(Markdown(extensions=["pymdownx.highlight", "toc"]))

    def render(identifier: str, **overrides: object) -> str:
        options = handler.get_options({**python_config["options"], **overrides})
        return handler.render(handler.collect(identifier, options), options)

    try:
        yield render
    finally:
        handler.teardown()


def test_overload_docstrings_are_rendered_with_public_signatures(
    render: Callable[..., str],
) -> None:
    html = render("aws_sdk_dynamodb.aio.client.AsyncDynamoDBClient.list_tables")
    # One signature that covers the request object and keyword arguments.
    assert rendered_signatures(html, "list_tables") == [
        "list_tables(request: ListTablesInput | ListTablesInputDict | None = None, "
        "/, *, plugins: list[Plugin] | None = None, "
        "**kwargs: Unpack[ListTablesInputDict]) ->"
    ]
    parameters = text_of(html).split("Parameters:")[1].split("Returns:")[0]
    for name in ("request", "plugins", "**kwargs"):
        assert name in parameters
    assert "Pass this or keyword" in parameters
    assert "Returns an array of table names" in html
    assert "ListTablesInputDict" in html
    assert "plugins" in html
    assert "kwargs" in html
    assert "*args" not in html
    sync_html = render("aws_sdk_dynamodb.client.DynamoDBClient.list_tables")
    assert len(rendered_signatures(sync_html, "list_tables")) == 1
    assert "**kwargs" in text_of(sync_html).split("Parameters:")[1]
    assert "Returns an array of table names" in sync_html
    assert "ListTablesInputDict" in sync_html
    assert "*args" not in sync_html
    dictionary_html = render("aws_sdk_dynamodb.models.ListTablesInputDict")
    assert "exclusive_start_table_name" in dictionary_html
    assert "limit" in dictionary_html


@pytest.mark.parametrize(
    ("client", "config"),
    [
        (
            "aws_sdk_dynamodb.client.DynamoDBClient",
            "aws_sdk_dynamodb.config.DynamoDBConfig",
        ),
        (
            "aws_sdk_dynamodb.aio.client.AsyncDynamoDBClient",
            "aws_sdk_dynamodb.aio.config.AsyncDynamoDBConfig",
        ),
    ],
)
def test_clients_show_their_constructor_and_configs_do_not(
    render: Callable[..., str], client: str, config: str
) -> None:
    # Mirror the options the generated index page uses for each directive.
    client_text = text_of(
        render(
            client,
            members=False,
            inherited_members=False,
            merge_init_into_class=True,
        )
    )
    client_name, config_name = client.rsplit(".", 1)[1], config.rsplit(".", 1)[1]
    assert (
        f"{client_name}(config: {config_name} | None = None, "
        "plugins: list[Plugin] | None = None, "
        f"**inputs: Unpack[{config_name}Overrides])"
    ) in client_text
    # Its members, inherited ones included, are documented separately.
    assert "_config" not in client_text
    assert "close" not in client_text
    # Configs are built with resolve(); calling the class directly raises.
    config_text = text_of(render(config))
    assert f"{config_name}(" not in config_text
    assert "resolve(" in config_text


@pytest.mark.parametrize(
    ("client", "is_async"),
    [
        ("aws_sdk_dynamodb.client.DynamoDBClient", False),
        ("aws_sdk_dynamodb.aio.client.AsyncDynamoDBClient", True),
    ],
)
def test_clients_show_the_close_they_inherit(
    render: Callable[..., str], client: str, is_async: bool
) -> None:
    html = render(f"{client}.close", heading_level=4)
    assert rendered_signatures(html, "close") == ["close() ->"]
    assert "Close this client and any resources held by its transport." in html
    assert ("async" in text_of(html).split("close()")[0]) is is_async


@pytest.mark.parametrize(
    "config",
    [
        "aws_sdk_dynamodb.config.DynamoDBConfig",
        "aws_sdk_dynamodb.aio.config.AsyncDynamoDBConfig",
    ],
)
def test_configs_list_the_fields_they_inherit(
    render: Callable[..., str], config: str
) -> None:
    text = text_of(render(config))
    for name in ("retry_mode", "max_attempts", "endpoint_uri", "transport"):
        assert f"{name}:" in text
    for name in ("resolution_context", "source_of"):
        assert f"{name}(" in text


def test_errors_list_the_attributes_they_inherit(render: Callable[..., str]) -> None:
    text = text_of(render("aws_sdk_dynamodb.models.ResourceNotFoundException"))
    for name in ("message", "retry_after", "is_retry_safe", "response_metadata"):
        assert f"{name}:" in text


def test_enums_list_their_values_without_private_members(
    render: Callable[..., str], tmp_path: Path
) -> None:
    generator = DocStubGenerator(client_dir("dynamodb"), tmp_path)
    enums = generator._analyze_client_package("aws_sdk_dynamodb").models.enums
    generator._generate_type_stubs(enums, "Enums", "Enum Class")
    # Listing members explicitly would skip the filters that drop private ones.
    assert "members:" not in (tmp_path / "enums" / "TableStatus.md").read_text()
    text = text_of(render("aws_sdk_dynamodb.models.TableStatus"))
    for name in ("ACTIVE", "CREATING", "is_unknown"):
        assert name in text
    for name in ("_missing_", "_smithy_unknown", "_value_"):
        assert name not in text


def test_clients_document_only_the_inherited_methods_allowed(tmp_path: Path) -> None:
    source = tmp_path / "fake_client.py"
    source.write_text(
        "class Base:\n"
        "    def close(self) -> None: ...\n"
        "    def new_base_method(self) -> None: ...\n"
        "    def paginate_base(self) -> None: ...\n"
        "class Client(Base):\n"
        "    def operation(self) -> None: ...\n"
        "    def paginate_operation(self) -> None: ...\n"
        "class Bare:\n"
        "    def operation(self) -> None: ...\n"
    )
    module = griffe.load(source.stem, search_paths=[tmp_path])
    generator = DocStubGenerator(tmp_path, tmp_path)
    client = module["Client"]
    # Operations and helpers come only from what the client declares.
    assert [op.name for op in generator._operation_methods(client)] == ["operation"]
    assert [m.name for m in generator._declared_methods(client)] == [
        "operation",
        "paginate_operation",
    ]
    assert [m.name for m in generator._extract_client_methods(client)] == ["close"]
    with pytest.raises(ValueError, match="Bare doesn't inherit close"):
        generator._extract_client_methods(module["Bare"])


def test_extension_preserves_existing_docstrings(tmp_path: Path) -> None:
    source = tmp_path / "overloaded.py"
    source.write_text(
        "from typing import overload\n"
        "@overload\n"
        "def documented(value: str) -> str:\n"
        '    """Overload description."""\n'
        "def documented(value):\n"
        '    """Implementation description."""\n'
        "@overload\n"
        "def undocumented(value: str) -> str: ...\n"
        "def undocumented(value): ...\n"
    )
    module = griffe.load(
        source.stem,
        search_paths=[tmp_path],
        extensions=griffe.load_extensions(OverloadDocstrings),
    )
    assert module["documented"].docstring.value == "Implementation description."
    assert module["undocumented"].docstring is None


def test_operation_overloads_merge_into_one_signature(tmp_path: Path) -> None:
    source = tmp_path / "fake_operations.py"
    source.write_text(
        "from typing import TypedDict, Unpack, overload\n"
        "class InputDict(TypedDict): ...\n"
        "class Client:\n"
        "    @overload\n"
        "    def operation(self, request: InputDict, /, *, plugins: list | None = None) -> int:\n"
        '        """Operation description.\n\n'
        "        Args:\n"
        "            plugins:\n"
        "                Plugins for this call.\n\n"
        "        Returns:\n"
        '            A number.\n        """\n'
        "    @overload\n"
        "    def operation(self, *, plugins: list | None = None, **kwargs: Unpack[InputDict]) -> int: ...\n"
        "    def operation(self, *args, plugins=None, **kwargs): ...\n"
        "    @overload\n"
        "    def other(self, value: int) -> int: ...\n"
        "    @overload\n"
        "    def other(self, value: str) -> str: ...\n"
        "    def other(self, value): ...\n"
    )
    module = griffe.load(
        source.stem,
        search_paths=[tmp_path],
        extensions=griffe.load_extensions(OverloadDocstrings, MergedOperationSignature),
    )
    operation = module["Client.operation"]
    assert operation.overloads is None
    assert [
        (p.name, p.kind, str(p.annotation), p.default) for p in operation.parameters
    ] == [
        ("self", ParameterKind.positional_or_keyword, "None", None),
        ("request", ParameterKind.positional_only, "InputDict | None", "None"),
        ("plugins", ParameterKind.keyword_only, "list | None", "None"),
        ("kwargs", ParameterKind.var_keyword, "Unpack[InputDict]", "{}"),
    ]
    assert str(operation.returns) == "int"
    # The description came from the request overload, and the Args section now
    # documents every way to pass the input, in signature order.
    sections = operation.docstring.parse("google")
    assert sections[0].value == "Operation description."
    [args] = [section for section in sections if section.kind.value == "parameters"]
    assert [p.name for p in args.value] == ["request", "plugins", "**kwargs"]
    assert any(section.kind.value == "returns" for section in sections)
    # Functions that aren't generated operations keep their overloads.
    assert len(module["Client.other"].overloads) == 2
