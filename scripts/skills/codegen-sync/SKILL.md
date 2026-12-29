---
name: codegen-sync
description: Prepare a codegen sync PR that moves the smithy-python pointer, regenerates the clients, and writes changelog fragments.
---

# Instructions for performing a code generation sync

A code generation sync is a standardized type of PR that updates the version of Smithy Python
in use here, regenerates all the clients, and updates any other packages published from here
to rely on the same set of upstream (smithy-python) dependencies.

## Prerequisites

- Adjacent checkout of smithy-python.
    - `./smithy-python` # codegen upstream
    - `./aws-sdk-python` # this repo
- `uv` and `git`. Fetch smithy-python so the target commit is present. `make clients`
  ignores its branch, but step 1 needs the target commit checked out.
- In a worktree of this repo, `../smithy-python` does not resolve. Export
  `SMITHY_PYTHON=<absolute path to smithy-python>`; the Makefile and the commands below
  use it.

## Steps

### 1. Determine a target commit

`codegen/smithy-python.toml` holds the commit that `make clients` generates from.

When performing a bump, use the latest commit on the `develop` branch of smithy-python
unless there is a reason to target another commit. A commit titled "Release YYYY-MM-DD" means the
runtime packages changed since the last release have been published to PyPI, which makes
it a good candidate. It may be followed by administrative commits like "merge main into develop" and 
"merge develop into main", in which case the latest of that group of commits can be taken.

If the latest commit is not a release and changes runtime code under
`packages/`, the generated clients may require runtime versions that are not published,
so it is likely not an appropriate target. If the target commit of smithy-python reports
pending publishes via `make what-will-release`, run in smithy-python with the target commit
checked out, then it is likely not a good candidate for the pointer bump. Stop here if that
is the case.

Confirm the `smithy-*` versions that the release commit declares are on PyPI before
continuing, because the regenerated clients will declare dependencies on them.

### 2. Check `aws-sdk-python` out to a new branch

Create the branch from `origin/develop`, using a worktree under `workspace/` (unversioned folder) if the main
checkout is in use:

```
git fetch origin develop
git worktree add -b <github-username>/chore/codegen-sync workspace/worktree-codegen-sync origin/develop
```
Use this worktree for the remaining steps if it was created.

### 3. Update the smithy-python pointer

In `codegen/smithy-python.toml`:

- Set `previous_commit` to the value `commit` had on `develop`.
- Set `commit` to the target commit.

Both must be full 40-character hashes, and they must differ. The pair bounds the range
that is linked in the changelog entries.

### 4. Run codegen

```
make clients
```

This clears each generated client except the paths kept by `codegen/gen_client.py`
(`.changes`, `CHANGELOG.md`, `examples`, `tests/functional`, `tests/integration`),
regenerates it from `codegen/aws-models/`, and applies `scripts/client-overlays`. The
generated `pyproject.toml` files carry the `smithy-*` version pins of the target
commit. The result is uncommitted changes under `clients/`.

Use `make gen <name>` to regenerate one client from the adjacent checkout as it is, for
example `make gen dynamodb`. It does not use the pinned commit, so the output can differ
from `make clients`.

### 5. Move the pins of the hand-written packages

`make clients` does not touch `packages/`. Clients and packages must stay co-installable,
so update the `smithy-*` specifiers in `packages/*/pyproject.toml` to the series the
regenerated clients now require. `make static-analysis` fails in `dep-specifiers` while
they disagree.

Update tests and internal APIs if any breakages are detected here.

### 6. Write the changelog fragments

Survey the smithy-python commits in the range from `previous_commit` to `commit`:

```
git -C "$SMITHY_PYTHON" log --oneline <previous_commit>..<commit>
```

Pick out the changes that a customer of the generated clients can observe, and write
one JSON fragment for each:

- `breaking`: removed or renamed public names, changed base classes, changed types. Say
  what the customer has to change.
- `feature`: new client capabilities, such as paginators, waiters or config options.
- `bugfix`: fixes to generated behavior.
- `enhancement`: other improvements, such as retry or header behavior.

Skip changes that do not reach generated clients, such as test, CI and design doc
changes. Leave out a feature that does not work yet, and say so in the PR description.

Omit a fragment from the clients it does not apply to. For example, a fragment about
paginators goes only to clients that have a `paginate_<operation>` method, and not to
clients with no paginated operations.

Each fragment is a `type` and a one-line `description` written for the customer. Start
the description with a link to the smithy-python range only if it helps locate the
change.

Create fragments with `scripts/changelog/new-entry.py`, which validates the type and
writes `.changes/next-release/<client>-<type>-<id>.json` in the named package. Pass
`--id codegen-sync-<topic>-<commit>`, with the full target commit hash, so that rerunning
the step overwrites the fragment and does not add a duplicate. Run it once for each client
the change applies to. This example writes one fragment to every client, so skip the
clients it does not apply to:

```
for client in clients/*/; do
  name=$(basename "$client")
  [ "$name" = aws-sdk-python ] && continue
  uv run --no-project --python 3.12 python scripts/changelog/new-entry.py \
    -t enhancement -p "$name" --id codegen-sync-retries-<commit> \
    -d 'Retry errors with a known throttling or transient error code.'
done
```

Single-quote `-d`: the shell runs backticks inside double quotes. Rerunning with the same
`--id` and a different `-t` replaces the earlier file.

Then add the baseline entry that links the whole range. Write its text into
`CODEGEN_SYNC_CHANGELOG.md` in the repo root, which is ignored by git, and run:

```
make fragments
```

This writes a fragment into each client's `.changes/next-release/`. A client whose
`smithy-*` requirement moved a major or minor series gets a `feature` fragment, which is
a minor bump. Any other client gets an `enhancement`, which is a patch bump. The command
refuses an empty `CODEGEN_SYNC_CHANGELOG.md`, or one older than 8 hours.

`make fragments` does not write `dependency` fragments, and no check fails without them.
Write one per moved `smithy-*` pin, for each client and each `packages/` package from
step 5, with one `--id` per dependency. A shared id keeps only the last:

```
uv run --no-project --python 3.12 python scripts/changelog/new-entry.py \
  -t dependency -p aws-sdk-s3 --id codegen-sync-smithy-core-<commit> \
  -d 'Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.'
```

Check the result with `make wwr`. Each planned bump must be at least the level of its
fragments. Lockstep releases and dependency ranges can raise it: a `feature` in one
client makes the release a minor.

### 7. Commit codegen diff

Commit the changes, allowing commit hooks to perform formatting if needed. The commit
message should be:

```
Upgrade to smithy-python at <short commit hash>
```

Add a description of the notable changes in the smithy-python range, such as the
behavior change that causes generated code to differ.

### 8. Open a PR

Open a PR to aws/aws-sdk-python targeting `develop`, using the commit as the PR title
(default behavior). For the PR body, the standard template may be ignored in favor of
the link that shows the commit range between the previous and current smithy-python
target commits:

```
https://github.com/smithy-lang/smithy-python/compare/<previous_commit>...<commit>
```

If available, we recommend using the GitHub CLI to open the PR.

### 9. Verify

Run the checks after the PR is open, so PR CI starts while they run locally. If a local
check fails, fix it and amend the commit, then force-push with lease to update the PR in
place.

```
make static-analysis
make test-unit
make test-functional
make docs-install
make docs
```

`make static-analysis` includes `wwr`, which prints what a release would publish. If the
target commit has runtime changes that are not published yet, point the checks at a
checkout with `SMITHY_RUNTIME=../smithy-python`. Do not merge a sync that only passes
this way.

If `make clients` changes the type of a member that handwritten tests in
`tests/functional` or `tests/integration` use, update those tests in the same change.
