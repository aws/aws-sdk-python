# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
import ast
from pathlib import Path

from aws_sdk_lambda_function_builder import pare


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _package(root: Path, name: str = "aws_sdk_demo") -> Path:
    _write(root / name / "__init__.py", "")
    return root / name


def test_deletes_models_and_client_stubs_only(tmp_path: Path) -> None:
    package = _package(tmp_path)
    for relative in (
        "models.pyi",
        "client.pyi",
        "aio/client.pyi",
        "_private/models_00.pyi",
        "_private/models_13.pyi",
        "_private/models_1.pyi",
        "_private/models_100.pyi",
        "_private/models_ab.pyi",
        "_private/models_.pyi",
        "_private/schemas_00.pyi",
        "other.pyi",
    ):
        _write(package / relative, "x: int\n")

    result = pare(tmp_path)

    assert sorted(p.relative_to(package).as_posix() for p in result.deleted_files) == [
        "_private/models_00.pyi",
        "_private/models_1.pyi",
        "_private/models_100.pyi",
        "_private/models_13.pyi",
        "aio/client.pyi",
        "client.pyi",
        "models.pyi",
    ]
    for kept in ("models_ab", "models_", "schemas_00"):
        assert (package / "_private" / f"{kept}.pyi").exists()
    assert (package / "other.pyi").exists()


def test_leaves_other_packages_untouched(tmp_path: Path) -> None:
    _package(tmp_path)
    source = '"""Doc."""\n\n# comment\nx = 1\n'
    other = _write(tmp_path / "smithy_core" / "__init__.py", source)
    stub = _write(tmp_path / "smithy_core" / "models.pyi", "x: int\n")
    metadata = _write(tmp_path / "aws_sdk_demo-1.0.dist-info" / "client.pyi", "")

    result = pare(tmp_path)

    assert other.read_text() == source
    assert stub.exists()
    assert metadata.exists()
    assert result.rewritten_files == ()


def test_removes_comments_and_blank_lines(tmp_path: Path) -> None:
    package = _package(tmp_path)
    module = _write(
        package / "mod.py",
        "# Copyright\n\n"
        "x = 1  # trailing\n\n\n"
        "def f():\n"
        "    # inside\n"
        "    return '#kept'\n",
    )

    pare(tmp_path)

    assert module.read_text() == "x = 1\ndef f():\n    return '#kept'\n"


def test_replaces_sole_docstring_with_pass(tmp_path: Path) -> None:
    package = _package(tmp_path)
    module = _write(
        package / "mod.py",
        '"""Module."""\n\n'
        "class A:\n"
        '    """Only a docstring."""\n\n'
        "class B:\n"
        '    """Doc."""\n'
        "    value = 1\n\n"
        "async def g():\n"
        '    """Doc."""\n',
    )

    pare(tmp_path)

    assert module.read_text() == (
        "class A:\n    pass\nclass B:\n    value = 1\nasync def g():\n    pass\n"
    )


def test_keeps_data_strings_and_their_blank_lines(tmp_path: Path) -> None:
    package = _package(tmp_path)
    source = 'TEMPLATE = """a\n\n\nb"""\nF = f"""x\n\n{TEMPLATE}"""\n'
    module = _write(package / "mod.py", source)

    pare(tmp_path)

    assert module.read_text() == source


def test_keeps_shebang_and_coding_cookie(tmp_path: Path) -> None:
    package = _package(tmp_path)
    source = "#!/usr/bin/env python\n# -*- coding: utf-8 -*-\nx = 1\n"
    module = _write(package / "mod.py", source)

    pare(tmp_path)

    assert module.read_text() == source


def test_preserves_program_semantics(tmp_path: Path) -> None:
    package = _package(tmp_path)
    source = (
        '"""Doc."""\n'
        "import os  # c\n\n"
        "class A:\n"
        '    """Doc."""\n'
        "    def m(self, a=(1,\n"
        "                   # inner\n"
        "                   2)):\n"
        '        """Doc."""\n'
        "        return a\n"
    )
    module = _write(package / "mod.py", source)

    pare(tmp_path)

    after = ast.dump(ast.parse(module.read_text()))
    assert "Doc." not in after
    compile(module.read_text(), "mod.py", "exec")


def test_skips_files_it_cannot_parse(tmp_path: Path) -> None:
    package = _package(tmp_path)
    broken = _write(package / "broken.py", "def (:\n# comment\n")

    result = pare(tmp_path)

    assert broken.read_text() == "def (:\n# comment\n"
    assert result.skipped_files == (broken,)


def test_is_idempotent_and_reports_sizes(tmp_path: Path) -> None:
    package = _package(tmp_path)
    _write(package / "mod.py", '"""Doc."""\n# comment\nx = 1\n')
    _write(package / "models.pyi", "x: int\n")

    first = pare(tmp_path)
    second = pare(tmp_path)

    assert first.bytes_saved > 0
    assert second.bytes_saved == 0
    assert second.rewritten_files == ()
    assert second.deleted_files == ()


def test_reports_package_sizes_largest_first(tmp_path: Path) -> None:
    small = _package(tmp_path, "aws_sdk_small")
    large = _package(tmp_path, "aws_sdk_large")
    _write(small / "mod.py", "x = 1\n")
    _write(large / "mod.py", "# " + "c" * 500 + "\nx = 1\n" * 50)
    _write(large / "models.pyi", "y" * 1000)

    result = pare(tmp_path)

    assert [p.name for p in result.largest(1)] == ["aws_sdk_large"]
    assert [p.name for p in result.largest()] == ["aws_sdk_large", "aws_sdk_small"]
    assert result.bytes_after == sum(p.bytes_after for p in result.packages)
    large_size = next(p for p in result.packages if p.name == "aws_sdk_large")
    assert large_size.bytes_before - large_size.bytes_after > 1500


def test_single_worker_matches_process_pool(tmp_path: Path) -> None:
    sources = '"""Doc."""\n# comment\nx = 1\n\n\ndef f():\n    """Doc."""\n'
    for name in ("serial", "pool"):
        package = _package(tmp_path / name)
        for index in range(40):
            _write(package / f"mod_{index}.py", sources)
        _write(package / "models.pyi", "x: int\n")

    serial = pare(tmp_path / "serial", workers=1)
    pooled = pare(tmp_path / "pool", workers=2)

    assert serial.bytes_after == pooled.bytes_after
    assert len(serial.rewritten_files) == len(pooled.rewritten_files) == 40
    for index in range(40):
        left = (tmp_path / "serial" / "aws_sdk_demo" / f"mod_{index}.py").read_text()
        right = (tmp_path / "pool" / "aws_sdk_demo" / f"mod_{index}.py").read_text()
        assert left == right == "x = 1\ndef f():\n    pass\n"
