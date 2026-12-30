DOCS_PORT ?= 8000
PYTHON_VERSION := 3.12

# Colocated smithy-python checkout that provides the codegen jars.
SMITHY_PYTHON ?= ../smithy-python

.PHONY: docs docs-generate docs-serve docs-clean docs-install docs-lock venv gen clients fragments alignment-fragments what-will-release wwr wwr-json pypi-existence publish-codegen aio-check meta-package-check static-analysis test-unit test-functional test-integration test-smoke test-integration-record \
	check-imports check-conventions check-api check-dependencies check-packaging check-import-stability verify-venv wheels import-probes api-snapshot \
	canonical-imports dunder-all source-order dynamic-imports banned-imports docstrings declared-deps import-cycles \
	dep-specifiers package-metadata package-metadata-fix version-consistency export-names exception-hierarchy secret-repr import-hygiene \
	import-deprecations import-side-effects import-cost wheel-contents type-completeness optional-deps lowest-bounds

# Each client and package runs in its own .venv. Dependencies outside this repo,
# including smithy-python, resolve from PyPI at the versions each one declares.
PROJECTS := $(patsubst %/pyproject.toml,%,$(wildcard clients/*/pyproject.toml packages/*/pyproject.toml))
RUFF_VERSION := 0.15.22
PYRIGHT_VERSION := 1.1.406
# A smithy-python checkout, such as one at the pinned commit, whose runtime packages
# the checks and tests use instead of the published ones, for clients generated
# against unreleased runtime changes.
# CAUTION: installed non-editable, since declared-deps can't map an editable
# install's imports to its distribution.
SMITHY_RUNTIME ?=
SMITHY_RUNTIME_PACKAGES := aws-sdk-signers smithy-aws-checksums smithy-aws-core smithy-aws-event-stream \
	smithy-cbor smithy-core smithy-http smithy-json smithy-test smithy-xml
SMITHY_RUNTIME_PATHS = $(if $(SMITHY_RUNTIME),$(addprefix $(abspath $(SMITHY_RUNTIME))/packages/,$(SMITHY_RUNTIME_PACKAGES)))
SMITHY_RUNTIME_WITH = $(addprefix --with ,$(SMITHY_RUNTIME_PATHS))
UV_RUN = uv run --python $(PYTHON_VERSION) $(SMITHY_RUNTIME_WITH) --project

# The verifications import, build and inspect every client and package together,
# so they share one venv holding all of them editable, plus the pinned tools.
# CAUTION: defined before any rule, since make expands prerequisites as it reads each rule.
VERIFY_VENV := .venv-verify
VERIFY_STAMP := $(VERIFY_VENV)/.installed
VERIFY = $(VERIFY_VENV)/bin/python scripts/verifications
# Wheels static-analysis builds once for every check that reads them.
VERIFY_WHEELS_DIR := build/verify-wheels

# Q Business is sunsetting; new application creation is unavailable.
# Lex Runtime V2 builds a live bot in each run. The account quota allows 5
# bot locale builds at a time, so runs that build at the same time can fail.
INTEGRATION_SKIP := clients/aws-sdk-qbusiness clients/aws-sdk-lex-runtime-v2

static-analysis:
	$(MAKE) meta-package-check
	$(MAKE) wwr
	SMITHY_RUNTIME_WITH="$(SMITHY_RUNTIME_WITH)" uv run --no-project --python $(PYTHON_VERSION) python scripts/project-checks/project_checks.py \
		$(RUFF_VERSION) $(PYRIGHT_VERSION) $(PYTHON_VERSION) $(PROJECTS)
	$(MAKE) aio-check
	$(MAKE) check-imports
	$(MAKE) check-conventions
	$(MAKE) wheels
	VERIFY_WHEELS=$(abspath $(VERIFY_WHEELS_DIR)) $(MAKE) check-api
	VERIFY_WHEELS=$(abspath $(VERIFY_WHEELS_DIR)) $(MAKE) check-dependencies
	VERIFY_WHEELS=$(abspath $(VERIFY_WHEELS_DIR)) $(MAKE) check-packaging
	$(MAKE) check-import-stability

test-unit: ## Runs each package's unit tests and the release tooling's tests, so CI checks them without AWS calls.
	$(call run_suite,test-unit,$(addprefix unit/,$(UNIT_PROJECTS) scripts/release),unit,$(TEST_JOBS))

# Each project runs in its own pytest process, several at a time. -k runs every
# project even after one fails; make still exits non-zero if any failed.
TEST_JOBS ?= $(shell nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)
# playback answers from committed recordings. Tests without recordings still call AWS.
INTEGRATION_MODE ?= playback
# Live calls can hit a connection fault or a throttle that outlasts the client's default 3 attempts.
LIVE_MAX_ATTEMPTS ?= 10
# Live suites slow enough to split across pytest-xdist workers within the client,
# which declares pytest-xdist in its test group.
INTEGRATION_WORKERS_clients/aws-sdk-s3 ?= 8
TEST_RESULTS := build/test-results
UNIT_PROJECTS := $(patsubst %/tests/unit,%,$(wildcard $(addsuffix /tests/unit,$(PROJECTS))))
FUNCTIONAL_PROJECTS = $(foreach p,$(PROJECTS),$(if $(shell find $(p)/tests -name 'test_*.py' -not -path '*/tests/unit/*' -not -path '*/tests/integration/*' -not -path '*/tests/smoke/*' 2>/dev/null | head -1),$(p)))
INTEGRATION_PROJECTS := $(filter-out $(INTEGRATION_SKIP),$(patsubst %/tests/integration,%,$(wildcard $(addsuffix /tests/integration,$(PROJECTS)))))
SMOKE_PROJECTS := $(filter-out $(INTEGRATION_SKIP),$(patsubst %/tests/smoke,%,$(wildcard $(addsuffix /tests/smoke,$(PROJECTS)))))
# Keeps each project's status line whole; needs GNU make 4.0 or later.
OUTPUT_SYNC := $(if $(filter output-sync,$(.FEATURES)),--output-sync=target)

# For target $(1), runs the per-project targets $(2) of suites $(3), $(4) at a time,
# then prints the results under $(TEST_RESULTS) in project order.
define run_suite
	@start=$$(date +%s); \
	rm -rf $(addprefix $(TEST_RESULTS)/,$(3)); \
	$(MAKE) --no-print-directory -k -j$(4) $(OUTPUT_SYNC) $(2); \
	status=$$?; \
	echo "== $(1) results"; \
	uv run --no-project --python $(PYTHON_VERSION) python scripts/test-results/report.py $(addprefix $(TEST_RESULTS)/,$(3)) || status=1; \
	echo "== $(1) finished in $$(( $$(date +%s) - start ))s (exit $$status)"; \
	exit $$status
endef

# Runs command $(1) for target $@, then $(2), writing the output to
# $(TEST_RESULTS)/$@.log and the exit code and seconds to $@.exit.
define run_project
	@mkdir -p $(dir $(TEST_RESULTS)/$@); \
	start=$$(date +%s); \
	$(1) > $(TEST_RESULTS)/$@.log 2>&1; \
	status=$$?; \
	$(2) \
	echo "$$status $$(( $$(date +%s) - start ))" > $(TEST_RESULTS)/$@.exit; \
	echo "== $@ finished in $$(( $$(date +%s) - start ))s (exit $$status)"; \
	exit $$status
endef

# Generated smoke tests call live services, so test-smoke runs them instead.
test-functional: ## Runs each client's and package's functional tests against in-process fakes, so CI checks them without AWS calls.
	$(call run_suite,test-functional,$(addprefix functional/,$(FUNCTIONAL_PROJECTS)),functional,$(TEST_JOBS))

test-integration: ## Runs the integration tests against their recordings, and live where a test can't be recorded, together with the smoke tests, so CI checks each client.
	$(call run_suite,test-integration,$(addprefix integration/,$(INTEGRATION_PROJECTS)) $(addprefix smoke/,$(SMOKE_PROJECTS)),integration smoke,$(TEST_JOBS))

# Smoke tests can't be recorded, so they always call the live service.
test-smoke: ## Runs the generated smoke tests against live services with your AWS credentials, to check that each client reaches its service.
	$(call run_suite,test-smoke,$(addprefix smoke/,$(SMOKE_PROJECTS)),smoke,$(TEST_JOBS))

unit/scripts/release: FORCE
	$(call run_project,uv run --no-project --python $(PYTHON_VERSION) --with pytest python -m pytest scripts/release/tests)

unit/%: FORCE
	$(call run_project,$(UV_RUN) $* --group test pytest $*/tests/unit)

# pytest exits 5 when a generated protocol test file has no cases.
functional/%: FORCE
	$(call run_project,$(UV_RUN) $* --group test pytest $*/tests --ignore=$*/tests/unit --ignore=$*/tests/integration --ignore=$*/tests/smoke,[ $$status -eq 5 ] && status=0;)

smoke/%: FORCE
	$(call run_project,AWS_MAX_ATTEMPTS=$(LIVE_MAX_ATTEMPTS) $(UV_RUN) $* --group test --all-extras pytest $*/tests/smoke --durations=5)

integration/%: FORCE
	$(call run_project,AWS_MAX_ATTEMPTS=$(LIVE_MAX_ATTEMPTS) SMITHY_PYTHON_TEST_MODE=$(INTEGRATION_MODE) $(UV_RUN) $* --group test --all-extras pytest $*/tests/integration --durations=5 $(if $(INTEGRATION_WORKERS_$*),-n $(INTEGRATION_WORKERS_$*)),if [ "$(INTEGRATION_MODE)" = record ] && [ -d $*/tests/integration/recordings ]; then uvx ruff@$(RUFF_VERSION) format --quiet --config $*/pyproject.toml $*/tests/integration/recordings; fi;)

test-integration-record: ## Runs the integration tests against live services with your AWS credentials and rewrites their recordings, formatted for commit, after writing or changing a test.
	@$(MAKE) --no-print-directory test-integration INTEGRATION_MODE=record

FORCE:

# Regenerate the clients of codegen/aws-models with the Python generator at the
# smithy-python commit in codegen/smithy-python.toml. Each client is cleared first,
# keeping only the paths in gen_client.py's KEEP, then scripts/client-overlays is applied.
clients:
	SMITHY_PYTHON=$(abspath $(SMITHY_PYTHON)) uv run python codegen/gen_client.py --all --pinned

# Only for a smithy-python pointer move: writes a changelog fragment from
# CODEGEN_SYNC_CHANGELOG.md for every generated client.
fragments:
	uv run --no-project --python $(PYTHON_VERSION) python codegen/gen_fragments.py

what-will-release: ## Catches a repo that cannot release, and shows what a release would publish and why.
	uv run --no-project --python $(PYTHON_VERSION) python scripts/release/plan.py $(WWR_ARGS)

wwr: what-will-release ## Short alias for what-will-release.

wwr-json: ## Gives release tooling the release plan as JSON on stdout, with no table or make echo to strip.
	@uv run --no-project --python $(PYTHON_VERSION) python scripts/release/plan.py --json -

# For packages added by hand in a pull request; GitHub runs it on each one.
# Keep it out of static-analysis, since release builds add clients themselves.
# Compares against PYPI_EXISTENCE_BASE; CI passes the pull request's base branch.
PYPI_EXISTENCE_BASE ?= origin/develop
pypi-existence: ## Catches new clients and packages that don't exist on PyPI, owned by aws, yet.
	uv run --no-project --python $(PYTHON_VERSION) python scripts/release/pypi_existence.py $(PYPI_EXISTENCE_BASE)

# Lets a lockstep minor release when clients have no change of their own, since the
# planner rejects a lockstep release in which a client has no fragment.
alignment-fragments: ## Writes the alignment fragment that lets clients without changes join a lockstep release.
	@set -e; \
	minor=$$(uv run --no-project --python $(PYTHON_VERSION) python scripts/release/plan.py --next-minor); \
	for p in clients/*; do \
		[ $$(basename $$p) = aws-sdk-python ] && continue; \
		ls $$p/.changes/next-release/*.json >/dev/null 2>&1 && continue; \
		uv run --no-project --python $(PYTHON_VERSION) python scripts/changelog/new-entry.py -t alignment -p $$(basename $$p) \
			-d "Aligned with the $$minor release of the AWS SDK clients."; \
	done

########################## Granular targets below ##########################

# Publishes the smithy-python Java codegen jars to the local Maven cache, for
# `codegen/gen_client.py --java`. No other target uses the Java generator.
publish-codegen:
	cd $(SMITHY_PYTHON)/codegen && ./gradlew :core:publishToMavenLocal :aws:core:publishToMavenLocal

# Regenerate one client from its service model with the Python generator in the
# $(SMITHY_PYTHON) checkout as it is: `make gen dynamodb`.
# Accepts dynamodb, aws_sdk_dynamodb, aws-sdk-dynamodb, or a hyphenated model name.
gen:
	SMITHY_PYTHON=$(abspath $(SMITHY_PYTHON)) uv run python codegen/gen_client.py $(filter-out gen,$(MAKECMDGOALS))

# Swallow the client-name argument so make does not treat it as a target.
# Scoped to `gen` so it does not mask typos in unrelated commands.
ifeq (gen,$(firstword $(MAKECMDGOALS)))
$(eval $(filter-out gen,$(MAKECMDGOALS)):;@:)
endif

# Enforces aio naming and separation in package and client sources.
aio-check: $(VERIFY_STAMP)
	$(VERIFY_VENV)/bin/python scripts/aio-naming/aio_naming.py

# Catches a client missing from aws-sdk-python's extras or in-repo sources, which
# would otherwise resolve from PyPI and fail on any unpublished version bump.
meta-package-check:
	uv run --no-project --python $(PYTHON_VERSION) python scripts/meta-package/meta_package.py

check-imports: ## Keeps the import graph explicit, acyclic, and free of test-only modules.
	$(MAKE) canonical-imports
	$(MAKE) import-cycles
	$(MAKE) dynamic-imports
	$(MAKE) banned-imports

check-conventions: ## Holds shipped code to our ordering, docstring, error, and secret-handling conventions.
	$(MAKE) source-order
	$(MAKE) docstrings
	$(MAKE) exception-hierarchy
	$(MAKE) secret-repr

check-api: ## Keeps the public API surface reviewed, typed, and exported under its own names.
	$(MAKE) api-snapshot
	$(MAKE) export-names
	$(MAKE) dunder-all
	$(MAKE) type-completeness

check-dependencies: ## Keeps declared dependencies honest for customers who install only some packages.
	$(MAKE) declared-deps
	$(MAKE) dep-specifiers
	$(MAKE) optional-deps
	$(MAKE) lowest-bounds

check-packaging: ## Keeps what we publish to PyPI consistent across packages.
	$(MAKE) package-metadata
	$(MAKE) version-consistency
	$(MAKE) wheel-contents

check-import-stability: ## Keeps importing our packages cheap and free of side effects.
	$(MAKE) import-probes
	$(MAKE) import-cost

$(VERIFY_STAMP): $(addsuffix /pyproject.toml,$(PROJECTS))
	uv venv --allow-existing --quiet --python $(PYTHON_VERSION) $(VERIFY_VENV)
	uv pip install --quiet --python $(VERIFY_VENV)/bin/python --all-extras \
		packaging==25.0 ruff==$(RUFF_VERSION) pyright==$(PYRIGHT_VERSION) \
		$(foreach p,$(PROJECTS),-e $(p) -r $(p)/pyproject.toml) $(SMITHY_RUNTIME_PATHS)
	touch $@

api-snapshot: $(VERIFY_STAMP) ## Records the public API surface and dual-mode mirrors of each package and asserts no git diff.
	$(VERIFY_VENV)/bin/python scripts/api-snapshot/api_snapshot.py

verify-venv: $(VERIFY_STAMP) ## Installs every client and package into the shared verification venv.

wheels: $(VERIFY_STAMP) ## Builds a wheel of every package into build/verify-wheels.
	rm -rf $(VERIFY_WHEELS_DIR)
	$(VERIFY)/build_wheels.py $(VERIFY_WHEELS_DIR)

canonical-imports: $(VERIFY_STAMP) ## Prevents re-export imports, which hide where symbols live and invite cycles.
	$(VERIFY)/canonical_imports.py

dunder-all: $(VERIFY_STAMP) ## Keeps __all__ in sync with the public surface that type checkers and docs read.
	$(VERIFY)/dunder_all.py

source-order: $(VERIFY_STAMP) ## Keeps the public API at the top of every file and class.
	$(VERIFY)/source_order.py

dynamic-imports: $(VERIFY_STAMP) ## Keeps every import visible to static tools.
	$(VERIFY)/dynamic_imports.py

banned-imports: $(VERIFY_STAMP) ## Keeps test-only modules out of shipped code.
	$(VERIFY)/banned_imports.py

docstrings: $(VERIFY_STAMP) ## Keeps the public API documented in editors and the API reference.
	$(VERIFY)/docstrings.py

declared-deps: $(VERIFY_STAMP) ## Catches imports that only work because something else installed the dependency.
	$(VERIFY)/declared_deps.py

import-cycles: $(VERIFY_STAMP) ## Catches cycles that make import success depend on import order.
	$(VERIFY)/import_cycles.py

dep-specifiers: $(VERIFY_STAMP) ## Keeps packages co-installable and in-repo version bounds current.
	$(VERIFY)/dep_specifiers.py

package-metadata: $(VERIFY_STAMP) ## Catches pyproject.toml drift between packages.
	$(VERIFY)/package_metadata.py

package-metadata-fix: $(VERIFY_STAMP) ## Repairs canonical classifiers and LICENSE files that package-metadata flags.
	$(VERIFY)/package_metadata.py --fix

version-consistency: $(VERIFY_STAMP) ## Keeps __version__ truthful for user agents and bug reports.
	$(VERIFY)/version_consistency.py

export-names: $(VERIFY_STAMP) ## Catches objects exported under a name other than their own.
	$(VERIFY)/export_names.py

exception-hierarchy: $(VERIFY_STAMP) ## Lets customers catch every SDK error with one except clause.
	$(VERIFY)/exception_hierarchy.py

secret-repr: $(VERIFY_STAMP) ## Keeps credentials out of logs and tracebacks.
	$(VERIFY)/secret_repr.py

import-probes: $(VERIFY_STAMP) ## Runs import-hygiene, import-deprecations and import-side-effects from one probe pass.
	$(VERIFY)/import_probes.py

import-hygiene: $(VERIFY_STAMP) ## Catches modules that only import after a sibling has warmed sys.modules.
	$(VERIFY)/import_hygiene.py

import-deprecations: $(VERIFY_STAMP) ## Catches removals that Python or a dependency has already scheduled.
	$(VERIFY)/import_deprecations.py

import-side-effects: $(VERIFY_STAMP) ## Keeps imports from overriding the host application's global state.
	$(VERIFY)/import_side_effects.py

import-cost: $(VERIFY_STAMP) ## Catches growth in how many of our modules an import loads.
	$(VERIFY)/import_cost.py

wheel-contents: $(VERIFY_STAMP) ## Catches wheels that miss source or py.typed, or that ship tests.
	$(VERIFY)/wheel_contents.py

type-completeness: $(VERIFY_STAMP) ## Verifies the py.typed promise as a customer's type checker sees it.
	$(VERIFY)/type_completeness.py

optional-deps: $(VERIFY_STAMP) ## Checks that a minimal install without extras works or fails clearly.
	$(VERIFY)/optional_deps.py

lowest-bounds: $(VERIFY_STAMP) ## Proves the declared lower bounds actually work.
	$(VERIFY)/lowest_bounds.py

venv:
	uv venv --allow-existing --python $(PYTHON_VERSION)

docs-lock: venv
	uv pip compile --generate-hashes requirements-docs.in -o requirements-docs.txt

docs-install: venv
	uv pip install -r requirements-docs.txt
	uv pip install -e clients/*

# The API reference is a hub plus one site per client, built from scratch into
# site/, which the release pipeline publishes. DOCS_CLIENTS="s3 ec2" builds only
# those clients.
DOCS_BUILD = uv run python scripts/docs/build_docs.py $(if $(DOCS_CLIENTS),--clients $(DOCS_CLIENTS)) $(if $(DOCS_JOBS),--jobs $(DOCS_JOBS))

docs-clean:
	rm -rf site build/docs

docs-generate: ## Writes the Zensical projects under build/docs without building them.
	$(DOCS_BUILD) --generate-only

docs: ## Builds the API reference into site.
	$(DOCS_BUILD)

# Served at the root, as the build's artifact is. The sites link by relative URL.
docs-serve: ## Previews site at http://127.0.0.1:$(DOCS_PORT)/.
	@[ -d site ] || $(MAKE) docs
	uv run python -m http.server $(DOCS_PORT) --bind 127.0.0.1 --directory site
