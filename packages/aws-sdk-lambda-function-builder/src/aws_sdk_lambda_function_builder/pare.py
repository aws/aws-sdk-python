# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
import ast
import enum
import io
import os
import re
import tokenize
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import cast

_PACKAGE_PREFIX = "aws_sdk_"
_STUB_NAME = re.compile(r"(models|client)\.pyi|models_\d+\.pyi")
_CODING_COOKIE = re.compile(r"^[ \t\f]*#.*?coding[:=][ \t]*[-\w.]+")
_DOCSTRING_OWNERS = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)

type _Owner = ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef
type _Edit = tuple[int, int, str]


@dataclass(frozen=True, kw_only=True)
class PackageSize:
    """On-disk size of one package directory before and after paring."""

    name: str
    bytes_before: int
    bytes_after: int


@dataclass(frozen=True, kw_only=True)
class PareResult:
    """Files changed by a pare call and the on-disk size of each package afterwards."""

    deleted_files: tuple[Path, ...]
    rewritten_files: tuple[Path, ...]
    skipped_files: tuple[Path, ...]
    packages: tuple[PackageSize, ...]

    @property
    def bytes_before(self) -> int:
        return sum(package.bytes_before for package in self.packages)

    @property
    def bytes_after(self) -> int:
        return sum(package.bytes_after for package in self.packages)

    @property
    def bytes_saved(self) -> int:
        return self.bytes_before - self.bytes_after

    def largest(self, count: int = 10) -> tuple[PackageSize, ...]:
        """The packages that take the most disk after paring, largest first."""
        ranked = sorted(self.packages, key=lambda p: p.bytes_after, reverse=True)
        return tuple(ranked[:count])


def pare(path: str | os.PathLike[str], *, workers: int | None = None) -> PareResult:
    """Deletes stubs, comments and docstrings from the aws_sdk_* packages directly under path."""
    packages = _packages(Path(path))
    before = [_directory_size(package) for package in packages]
    deleted: list[Path] = []
    sources: list[Path] = []
    for package in packages:
        for file in sorted(package.rglob("*")):
            if not file.is_file():
                continue
            if _STUB_NAME.fullmatch(file.name):
                file.unlink()
                deleted.append(file)
            elif file.suffix == ".py":
                sources.append(file)
    if workers == 1:
        outcomes = [_pare_file(file) for file in sources]
    else:
        # CAUTION: on platforms that spawn worker processes, a calling script needs an
        # `if __name__ == "__main__"` guard, or pass workers=1.
        with ProcessPoolExecutor(max_workers=workers) as pool:
            outcomes = list(pool.map(_pare_file, sources, chunksize=16))
    rewritten = [
        f for f, outcome in zip(sources, outcomes) if outcome is _Outcome.REWRITTEN
    ]
    skipped = [
        f for f, outcome in zip(sources, outcomes) if outcome is _Outcome.SKIPPED
    ]
    return PareResult(
        deleted_files=tuple(deleted),
        rewritten_files=tuple(rewritten),
        skipped_files=tuple(skipped),
        packages=tuple(
            PackageSize(
                name=package.name,
                bytes_before=size,
                bytes_after=_directory_size(package),
            )
            for package, size in zip(packages, before)
        ),
    )


class _Outcome(enum.Enum):
    UNCHANGED = enum.auto()
    REWRITTEN = enum.auto()
    SKIPPED = enum.auto()


def _pare_file(file: Path) -> _Outcome:
    data = file.read_bytes()
    stripped = _strip(data)
    if stripped is None:
        return _Outcome.SKIPPED
    if stripped == data:
        return _Outcome.UNCHANGED
    file.write_bytes(stripped)
    return _Outcome.REWRITTEN


def _packages(root: Path) -> list[Path]:
    return [
        child
        for child in sorted(root.iterdir())
        if child.name.startswith(_PACKAGE_PREFIX) and (child / "__init__.py").is_file()
    ]


def _directory_size(directory: Path) -> int:
    return sum(f.stat().st_size for f in directory.rglob("*") if f.is_file())


def _strip(data: bytes) -> bytes | None:
    """Returns the file without comments and docstrings, or None if it can't be proven equivalent."""
    try:
        source = data.decode("utf-8")
        if "\r" in source:
            return None
        tree = ast.parse(source)
        lines = source.split("\n")
        starts = _line_starts(lines)
        owners = _docstring_owners(tree)
        edits = [
            *_docstring_edits(owners, lines, starts),
            *_comment_edits(source, starts),
        ]
        _remove_docstrings(owners)
        for start, end, replacement in sorted(edits, reverse=True):
            source = source[:start] + replacement + source[end:]
        result = _drop_blank_lines(source)
        if not _same(tree, ast.parse(result)):
            return None
    except (UnicodeDecodeError, SyntaxError, ValueError, tokenize.TokenError):
        return None
    return result.encode("utf-8")


def _docstring(node: _Owner) -> ast.Expr | None:
    first = node.body[0] if node.body else None
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    ):
        return first
    return None


def _docstring_owners(tree: ast.AST) -> list[_Owner]:
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, _DOCSTRING_OWNERS) and _docstring(node) is not None
    ]


def _remove_docstrings(owners: list[_Owner]) -> None:
    for node in owners:
        del node.body[0]
        if not node.body:
            node.body.append(ast.Pass())


def _same(a: object, b: object) -> bool:
    if type(a) is not type(b):
        return False
    if isinstance(a, ast.AST):
        return all(
            _same(getattr(a, field, None), getattr(b, field, None))
            for field in a._fields
        )
    if isinstance(a, list):
        other = cast("list[object]", b)
        return len(a) == len(other) and all(map(_same, a, other))
    return a == b


def _line_starts(lines: list[str]) -> list[int]:
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line) + 1)
    return starts


def _docstring_edits(
    owners: list[_Owner], lines: list[str], starts: list[int]
) -> list[_Edit]:
    edits: list[_Edit] = []
    for node in owners:
        docstring = _docstring(node)
        assert docstring is not None
        assert docstring.end_lineno is not None
        assert docstring.end_col_offset is not None
        start = starts[docstring.lineno - 1] + _char_col(
            lines[docstring.lineno - 1], docstring.col_offset
        )
        end = starts[docstring.end_lineno - 1] + _char_col(
            lines[docstring.end_lineno - 1], docstring.end_col_offset
        )
        only_statement = len(node.body) == 1
        edits.append((start, end, "pass" if only_statement else ""))
    return edits


def _comment_edits(source: str, starts: list[int]) -> list[_Edit]:
    edits: list[_Edit] = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.COMMENT:
            continue
        row, col = token.start
        if row == 1 and token.string.startswith("#!"):
            continue
        if row <= 2 and _CODING_COOKIE.match(token.line):
            continue
        begin = starts[row - 1]
        # CAUTION: trims the whitespace before the comment so no trailing spaces remain.
        start = begin + len(token.line[:col].rstrip())
        edits.append((start, begin + col + len(token.string), ""))
    return edits


def _drop_blank_lines(source: str) -> str:
    inside_string: set[int] = set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.start[0] != token.end[0]:
            inside_string.update(range(token.start[0] + 1, token.end[0] + 1))
    kept = [
        line
        for number, line in enumerate(source.split("\n"), start=1)
        if line.strip() or number in inside_string
    ]
    return "\n".join(kept) + "\n" if kept else ""


def _char_col(line: str, byte_col: int) -> int:
    return len(line.encode("utf-8")[:byte_col].decode("utf-8"))
