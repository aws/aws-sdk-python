"""Tests for the release planner."""

import json
from pathlib import Path

import pytest

from scripts.release.plan import InvalidState, main, next_lockstep_version, plan_release


def add_package(
    root: Path,
    directory: str,
    name: str,
    version: str,
    fragments: tuple[str, ...] = (),
    released: bool = True,
    deps: tuple[str, ...] = (),
    extras: tuple[str, ...] = (),
) -> None:
    path = root / directory / name
    path.mkdir(parents=True)
    dependencies = ", ".join(f'"{dep}"' for dep in deps)
    optional = "".join(f'x{i} = ["{extra}"]\n' for i, extra in enumerate(extras))
    (path / "pyproject.toml").write_text(
        f'[project]\nname = "{name}"\nversion = "{version}"\n'
        f"dependencies = [{dependencies}]\n[project.optional-dependencies]\n{optional}"
    )
    changes = path / ".changes"
    (changes / "next-release").mkdir(parents=True)
    if released:
        (changes / f"{version}.json").write_text('{"changes": []}')
    for index, change_type in enumerate(fragments):
        fragment = {"type": change_type, "description": "d"}
        (changes / "next-release" / f"{index}.json").write_text(json.dumps(fragment))


def versions(root: Path) -> dict[str, str]:
    return {p.name: p.new_version for p in plan_release(root).plan.packages}


def test_model_only_patches(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    add_package(tmp_path, "clients", "aws-sdk-b", "0.13.4")
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    release = plan_release(tmp_path)

    assert release.lockstep is None
    assert {p.name: (p.new_version, p.change_type) for p in release.plan.packages} == {
        "aws-sdk-a": ("0.13.2", "patch"),
        "aws-sdk-python": ("0.13.2", "patch"),
    }


def test_feature_triggers_lockstep(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("feature",))
    add_package(tmp_path, "clients", "aws-sdk-b", "0.13.4", ("api-change",))
    add_package(tmp_path, "clients", "aws-sdk-c", "0.12.9", ("alignment",))
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    release = plan_release(tmp_path)

    assert release.lockstep == "0.14.0"
    assert versions(tmp_path) == {
        "aws-sdk-a": "0.14.0",
        "aws-sdk-b": "0.14.0",
        "aws-sdk-c": "0.14.0",
        "aws-sdk-python": "0.14.0",
    }


def test_lockstep_uses_highest_released_minor(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("feature",))
    add_package(tmp_path, "clients", "aws-sdk-b", "0.15.0", ("api-change",))
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    assert next_lockstep_version(tmp_path) == "0.16.0"


def test_lockstep_with_missing_fragments_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("feature",))
    add_package(tmp_path, "clients", "aws-sdk-b", "0.13.1")
    add_package(tmp_path, "clients", "aws-sdk-c", "0.13.1")
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    with pytest.raises(InvalidState) as error:
        plan_release(tmp_path)
    assert error.value.problems[1:] == ["  aws-sdk-b", "  aws-sdk-c"]

    assert main(["--root", str(tmp_path)]) == 1
    err = capsys.readouterr().err
    assert "aws-sdk-b" in err and "aws-sdk-c" in err


def test_meta_package_without_fragment_follows_lockstep(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("feature",))
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1")

    release = plan_release(tmp_path)

    assert {p.name: p.new_version for p in release.plan.packages}[
        "aws-sdk-python"
    ] == "0.14.0"


@pytest.mark.parametrize("version", ["1.0.0", "4.2.0"])
def test_client_major_other_than_0_or_4_is_invalid(
    tmp_path: Path, version: str
) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", version, ("api-change",))

    with pytest.raises(InvalidState) as error:
        plan_release(tmp_path)

    assert error.value.problems == [
        f"aws-sdk-a is at {version}; clients and the meta-package must be 0.x"
    ]


def write_pyproject(root: Path, directory: str, name: str, body: str) -> Path:
    path = root / directory / name
    (path / ".changes" / "next-release").mkdir(parents=True)
    (path / "pyproject.toml").write_text(f'[project]\nname = "{name}"\n{body}')
    return path


def test_missing_version_is_reported(tmp_path: Path) -> None:
    write_pyproject(tmp_path, "clients", "aws-sdk-a", "")

    with pytest.raises(InvalidState) as error:
        plan_release(tmp_path)

    assert error.value.problems == [
        "aws-sdk-a: no version in pyproject.toml and no hatch version path"
    ]


def test_missing_dunder_version_is_reported(tmp_path: Path) -> None:
    path = write_pyproject(
        tmp_path,
        "packages",
        "aws-credentials-x",
        'dynamic = ["version"]\n[tool.hatch.version]\npath = "init.py"\n',
    )
    (path / "init.py").write_text("")

    with pytest.raises(InvalidState) as error:
        plan_release(tmp_path)

    assert error.value.problems == ["aws-credentials-x: no __version__ in init.py"]


def test_malformed_versions_are_reported_together(tmp_path: Path) -> None:
    write_pyproject(tmp_path, "clients", "aws-sdk-a", 'version = "0.13"\n')
    write_pyproject(tmp_path, "clients", "aws-sdk-b", 'version = "0.13.1rc1"\n')

    with pytest.raises(InvalidState) as error:
        plan_release(tmp_path)

    assert error.value.problems == [
        "aws-sdk-a: version '0.13' is not major.minor.patch",
        "aws-sdk-b: version '0.13.1rc1' is not major.minor.patch",
    ]


def test_exact_pin_of_an_in_repo_package_is_invalid(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    add_package(
        tmp_path, "packages", "aws-credentials-x", "0.5.0", deps=("aws-sdk-a==0.13.1",)
    )

    with pytest.raises(InvalidState) as error:
        plan_release(tmp_path)

    assert error.value.problems == [
        "aws-credentials-x pins in-repo dependency aws-sdk-a with ==; use ~="
    ]


def test_unreleased_client_does_not_trigger_lockstep(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    add_package(
        tmp_path, "clients", "aws-sdk-new", "0.13.0", ("feature",), released=False
    )
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    release = plan_release(tmp_path)

    assert release.lockstep is None
    assert {p.name: p.new_version for p in release.plan.packages}[
        "aws-sdk-new"
    ] == "0.13.0"


def test_unreleased_client_joins_lockstep_minor(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("feature",))
    add_package(
        tmp_path, "clients", "aws-sdk-new", "0.13.0", ("feature",), released=False
    )
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    assert versions(tmp_path)["aws-sdk-new"] == "0.14.0"


def test_unreleased_client_without_fragment_blocks_lockstep(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("feature",))
    add_package(tmp_path, "clients", "aws-sdk-new", "0.13.0", released=False)
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    with pytest.raises(InvalidState, match="aws-sdk-new"):
        plan_release(tmp_path)


def test_meta_package_follows_lockstep(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("feature",))
    add_package(
        tmp_path,
        "clients",
        "aws-sdk-python",
        "0.13.1",
        ("dependency",),
        extras=("aws_sdk_a~=0.13.0",),
    )

    assert versions(tmp_path)["aws-sdk-python"] == "0.14.0"


def test_meta_package_feature_triggers_lockstep(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("feature",))

    assert versions(tmp_path) == {"aws-sdk-a": "0.14.0", "aws-sdk-python": "0.14.0"}


def test_packages_use_generic_rules(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))
    add_package(tmp_path, "packages", "aws-credentials-x", "0.5.0", ("enhancement",))
    add_package(tmp_path, "packages", "aws-credentials-y", "0.5.0", ("feature",))
    add_package(tmp_path, "packages", "aws-credentials-z", "1.2.3", ("breaking",))
    add_package(tmp_path, "packages", "aws-credentials-w", "0.5.0", ("breaking",))
    add_package(
        tmp_path,
        "packages",
        "aws-credentials-dep",
        "0.2.0",
        ("bugfix",),
        deps=("aws-credentials-y~=0.5.0",),
    )

    result = versions(tmp_path)

    assert result["aws-credentials-x"] == "0.5.1"
    assert result["aws-credentials-y"] == "0.6.0"
    assert result["aws-credentials-z"] == "2.0.0"
    assert result["aws-credentials-w"] == "0.6.0"
    assert result["aws-credentials-dep"] == "0.3.0"
    assert result["aws-sdk-a"] == "0.13.2"


def test_package_without_fragments_does_not_release(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    add_package(tmp_path, "packages", "aws-credentials-x", "0.5.0")

    assert versions(tmp_path) == {"aws-sdk-a": "0.13.2"}


def test_package_minor_propagates_to_client_and_triggers_lockstep(
    tmp_path: Path,
) -> None:
    add_package(tmp_path, "packages", "aws-credentials-x", "0.5.0", ("feature",))
    add_package(
        tmp_path,
        "clients",
        "aws-sdk-a",
        "0.13.1",
        ("api-change",),
        deps=("aws-credentials-x~=0.5.0",),
    )
    add_package(tmp_path, "clients", "aws-sdk-b", "0.13.1", ("api-change",))
    add_package(tmp_path, "clients", "aws-sdk-python", "0.13.1", ("dependency",))

    result = versions(tmp_path)

    assert result["aws-credentials-x"] == "0.6.0"
    assert (
        result["aws-sdk-a"]
        == result["aws-sdk-b"]
        == result["aws-sdk-python"]
        == "0.14.0"
    )


def test_client_breaking_is_clamped_to_minor(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.4.2", ("breaking",))
    add_package(tmp_path, "clients", "aws-sdk-b", "0.4.0", ("api-change",))
    add_package(tmp_path, "clients", "aws-sdk-python", "0.4.2", ("dependency",))

    assert versions(tmp_path) == {
        "aws-sdk-a": "0.5.0",
        "aws-sdk-b": "0.5.0",
        "aws-sdk-python": "0.5.0",
    }


def test_alignment_alone_patches(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("alignment",))

    assert versions(tmp_path) == {"aws-sdk-a": "0.13.2"}


def test_unknown_fragment_type_is_invalid(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("bogus",))

    with pytest.raises(InvalidState, match="aws-sdk-a"):
        plan_release(tmp_path)


def test_summary_file_is_not_a_fragment(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1")
    (tmp_path / "clients/aws-sdk-a/.changes/next-release/SUMMARY.json").write_text(
        '{"summary": "s"}'
    )

    assert versions(tmp_path) == {}


def test_version_read_from_hatch_path(tmp_path: Path) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    path = tmp_path / "clients/aws-sdk-a"
    (path / "pyproject.toml").write_text(
        '[project]\nname = "aws-sdk-a"\ndynamic = ["version"]\n'
        '[tool.hatch.version]\npath = "src/a/__init__.py"\n'
    )
    (path / "src/a").mkdir(parents=True)
    (path / "src/a/__init__.py").write_text('__version__ = "0.13.1"\n')

    assert versions(tmp_path) == {"aws-sdk-a": "0.13.2"}


def test_json_schema(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    add_package(
        tmp_path, "clients", "aws-sdk-new", "0.13.0", ("feature",), released=False
    )

    assert main(["--root", str(tmp_path), "--json", "-"]) == 0
    data = json.loads(capsys.readouterr().out)

    assert list(data) == ["packages"]
    keys = [
        "name",
        "current_version",
        "new_version",
        "change_type",
        "path",
        "changelog_note",
    ]
    assert all(list(package) == keys for package in data["packages"])
    assert data["packages"][0] == {
        "name": "aws-sdk-a",
        "current_version": "0.13.1",
        "new_version": "0.13.2",
        "change_type": "patch",
        "path": str(tmp_path / "clients/aws-sdk-a"),
        "changelog_note": None,
    }


def test_json_file_and_table(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1", ("api-change",))
    out = tmp_path / "plan.json"

    assert main(["--root", str(tmp_path), "--json", str(out)]) == 0

    assert json.loads(out.read_text())["packages"][0]["name"] == "aws-sdk-a"
    assert "aws-sdk-a" in capsys.readouterr().out


def test_next_minor_flag(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    add_package(tmp_path, "clients", "aws-sdk-a", "0.13.1")

    assert main(["--root", str(tmp_path), "--next-minor"]) == 0
    assert capsys.readouterr().out.strip() == "0.14"
