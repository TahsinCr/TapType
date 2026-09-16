.PHONY: venv install run clean uninstall

PY ?= python3
VENV := venv
BIN := $(VENV)/bin

venv:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements.txt
	$(BIN)/pip install -e .
	@echo "✓ venv hazır — çalıştır: source $(VENV)/bin/activate && taptype"

install: venv

run:
	$(BIN)/taptype

clean:
	rm -rf __pycache__ taptype/__pycache__ .pytest_cache
	rm -rf build dist *.egg-info
	rm -f assets/click.wav /tmp/taptype_click.wav
	find . -name "*.pyc" -delete

uninstall:
	deactivate 2>/dev/null || true; rm -rf $(VENV)
	rm -rf ~/.cache/taptype 2>/dev/null || true
	@echo "✓ venv silindi — tertemiz"

fmt:
	$(BIN)/python -m py_compile taptype/*.py && echo "✓ syntax ok"
