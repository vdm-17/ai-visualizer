OS ?= $(shell echo %OS%)
RUN_ARGS ?=
TEST_ARGS ?=
GENERATE_LOCALES ?=

ifeq ($(OS),Windows_NT)
	VCPKG_SETUP_SCRIPT := bundle\vcpkg\bootstrap-vcpkg.bat
else
	VCPKG_SETUP_SCRIPT := bundle/vcpkg/bootstrap-vcpkg.sh
endif

.PHONY: 
	setup
	check-deps
	sync-deps
	check-models
	sync-models
	check-config
	sync-config
	check-sync
	sync
	check-types
	lint
	fix-lint
	check-format
	format
	check-code
	fix-code
	check
	fix
	test
	generate-locales
	compile-locales
	install-mermaid-doc
	build-package
	build-image
	build-bundle
	build-installer
	build
	run-cli
	run-container

setup:
	@echo "Installing pipx..."
	pip install --user pipx
	pipx ensurepath
	@echo "Installing uv..."
	pipx install uv
	@echo "Installing project..."
	uv sync --frozen
	@echo "Installing git hooks..."
	uv run prek install

check-deps:
	@echo "Checking dependencies syncing..."
	uv sync --check
sync-deps:
	@echo "Syncing dependencies..."
	uv sync

check-models:
	@echo "Checking models syncing..."
	uv run datamodel-codegen --profile api-config --check
sync-models:
	@echo "Syncing models..."
	uv run datamodel-codegen --profile api-config

check-config:
	@echo "Checking config syncing..."
	uv run scripts/generate_config.py --check
sync-config:
	@echo "Syncing config..."
	uv run scripts/generate_config.py

check-sync: check-deps check-models check-config
sync: sync-deps sync-models sync-config

check-types:
	@echo "Checking static types..."
	uv run basedpyright

lint:
	@echo "Linting code..."
	uv run ruff check
fix-lint:
	@echo "Fixing code linting..."
	uv run ruff check --fix

check-format:
	@echo "Checking code formatting..."
	uv run ruff format --check
format:
	@echo "Formatting code..."
	uv run ruff format

check-code: check-types lint check-format
fix-code: fix-lint format

check: check-sync check-code
fix: fix-code sync

test:
	@echo "Testing app..."
	docker compose run --build --rm test ${TEST_ARGS}

generate-locales:
	@echo "Generating locale templates..."
	uv run scripts/generate_locales.py ${GENERATE_LOCALES}
compile-locales:
	@echo "Compiling locales..."
	uv run scripts/compile_locales.py

install-mermaid-doc:
	@echo "Installing mermaid documentation..."
	uv run scripts/install_mermaid_doc.py

build-package:
	@echo "Building python package..."
	uv build
build-image:
	@echo "Building app image..."
	docker compose build
build-bundle:
	@echo "Building app bundle..."
	uv run ./bundle/build.py
build-installer:
	@echo "Building bundle installer..."
	uv run ./installer/build.py
build: build-package build-image build-bundle build-installer

run-cli:
	@echo "Running app cli..."
	uv run ai-visualizer ${RUN_ARGS}
run-container:
	@echo "Running app container..."
	docker compose run --build --rm app ${RUN_ARGS}
