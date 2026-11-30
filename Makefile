.PHONY: install test test-all lint format reproduce reproduce-quick docs docs-build app api mobile

install:          ## install everything for development
	pip install -e ".[all]"

test:             ## fast tests
	pytest -m "not slow"

test-all:         ## all tests, including paper-regression runs
	pytest

lint:             ## lint and check formatting
	ruff check .
	ruff format --check src tests apps/api apps/streamlit

format:           ## auto-format
	ruff format src tests apps/api apps/streamlit
	ruff check . --fix

reproduce-quick:  ## feasibility study, small (about a minute)
	feed reproduce --quick --out results/quick

reproduce:        ## feasibility study at paper settings (about 10 minutes)
	feed reproduce --out results

docs:             ## serve docs at http://127.0.0.1:8000
	mkdocs serve

docs-build:
	mkdocs build --strict

app:              ## Streamlit demo
	streamlit run apps/streamlit/app.py

api:              ## FastAPI backend for the phone app
	uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

mobile:           ## Expo phone app
	cd apps/mobile && npm install && npx expo start
