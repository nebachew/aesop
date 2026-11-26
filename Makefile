PY ?= python3

.PHONY: setup validate smoke radio film test clean

setup:
	$(PY) -m pip install -r requirements.txt

validate:
	$(PY) -m pipeline.validate

smoke:
	$(PY) -m pipeline.smoke_test

radio:
	$(PY) -m pipeline.run --radio

film:
	$(PY) -m pipeline.run

test:
	$(PY) -m tests.offline_test

clean:
	rm -rf outputs/build outputs/final
