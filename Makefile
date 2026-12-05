PYTHON ?= python

.PHONY: setup test generate validate eval-dry eval-gemini analyze web-build demo

setup:
	$(PYTHON) -m pip install -r requirements.txt
	cd web && npm install

test:
	$(PYTHON) -m pytest -v

generate:
	$(PYTHON) -m charttrap generate --n 300 --seed 42

validate:
	$(PYTHON) -m charttrap validate

eval-dry:
	$(PYTHON) -m charttrap eval --dry-run

eval-gemini:
	$(PYTHON) -m charttrap eval --models gemini-3.5-flash-lite --concurrency 3
	$(PYTHON) -m charttrap analyze

analyze:
	$(PYTHON) -m charttrap analyze

web-build:
	cd web && npm run build

demo:
	$(PYTHON) -m charttrap all --n 150 --seed 42 --dry-run
	cd web && npm run dev
