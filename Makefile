.DEFAULT_GOAL := help
APP := src/mangetamain_analytics/main.py
SAMPLE := data/sample
# Folder of the full dataset: make full DATA_DIR=/path/to/kaggle
DATA_DIR ?= data/full
PORT ?= 8501
# Ratings file of the full dataset: make full RATINGS=RAW_interactions.csv
RATINGS ?= interactions_train.csv

.PHONY: help install sample demo full findings test lint format clean

help:    ## List the targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

install: ## Create the environment and install the project
	uv sync

sample:  ## Generate and prepare the synthetic sample
	uv run make_sample --data-dir $(SAMPLE)
	uv run prepare_data --data-dir $(SAMPLE) > /dev/null

demo: sample ## Run the application on the synthetic sample
	DATA_DIR=$(SAMPLE) uv run streamlit run $(APP) --server.port $(PORT)

full:    ## Prepare the Kaggle files found in DATA_DIR and run the application
	uv run prepare_data --data-dir "$(DATA_DIR)" --interactions "$(RATINGS)"
	DATA_DIR="$(DATA_DIR)" uv run streamlit run $(APP) --server.port $(PORT)

findings: ## Recompute docs/findings.md from the full dataset in DATA_DIR
	uv run make_findings --data-dir "$(DATA_DIR)"

test:    ## Run the tests
	uv run pytest

lint:    ## Static checks
	uv run ruff check .
	uv run ruff format --check .

format:  ## Format the code
	uv run ruff check --fix .
	uv run ruff format .

clean:   ## Remove the sample and the caches
	rm -rf $(SAMPLE) .pytest_cache .ruff_cache
