PYTHON ?= python
.PHONY: up down test lint db-reset data train eval demo
up:
	$(PYTHON) scripts/bootstrap.py
	$(PYTHON) scripts/prepare_docker.py
	$(PYTHON) -m scripts.docker compose up -d --wait --wait-timeout 180
down:
	$(PYTHON) -m scripts.docker compose down
test:
	$(PYTHON) scripts/with_env.py $(PYTHON) -m pytest -q
lint:
	$(PYTHON) -m ruff check .
db-reset:
	$(PYTHON) -m scripts.test_environment
data:
	$(PYTHON) scripts/with_env.py $(PYTHON) -m dvc repro
train:
	$(PYTHON) scripts/with_env.py $(PYTHON) -m ml.train
eval:
	$(PYTHON) scripts/with_env.py $(PYTHON) -m ml.evaluate
demo:
	$(PYTHON) scripts/with_docker_env.py $(PYTHON) -m scripts.demo_simulation
