.PHONY: venv install run clean uninstall

# default python
PY ?= python3
VENV := venv
BIN := $(VENV)/bin

venv:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements.txt
	$(BIN)/pip install -e .
	@echo "✓ venv hazır — çalıştır: source $(VENV)/bin/activate && typing-monkey"

install: venv

run:
	$(BIN)/typing-monkey

clean:
	rm -rf __pycache__ typing_monkey/__pycache__ .pytest_cache
	rm -rf build dist *.egg-info
	rm -f assets/click.wav /tmp/typing_monkey_click.wav
	find . -name "*.pyc" -delete

uninstall:
	deactivate 2>/dev/null || true; rm -rf $(VENV)
	rm -rf ~/.cache/typing-monkey 2>/dev/null || true
	@echo "✓ venv silindi — tertemiz"

fmt:
	$(BIN)/python -m py_compile typing_monkey/*.py && echo "✓ syntax ok"
