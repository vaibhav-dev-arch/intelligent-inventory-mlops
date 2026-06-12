.PHONY: install setup init train monitor test clean help

help:
	@echo "Available commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make setup      - Set up environment and database"
	@echo "  make init       - Initialize database with sample data"
	@echo "  make train      - Train models"
	@echo "  make monitor    - Run model monitoring"
	@echo "  make test       - Run tests"
	@echo "  make run        - Start API server"
	@echo "  make clean      - Clean generated files"

install:
	pip install -r requirements.txt

setup:
	cp .env.example .env
	@echo "Please edit .env with your configuration"

init:
	python scripts/init_db.py

train:
	python src/training/train_models.py --config config/training_config.yaml

monitor:
	python monitoring/monitor_models.py

test:
	pytest tests/ -v

run:
	uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/

