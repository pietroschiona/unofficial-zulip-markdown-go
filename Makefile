GO ?= go
PY ?= python3
BIN := port/bin/zulipmd
IMAGE := zulip-md-py:1

.PHONY: all build test corpus oracle bench image clean charts charts-check charts-test verify

all: build test

build:
	cd port && $(GO) build -trimpath -o bin/zulipmd ./cmd/zulipmd
	cd port && $(GO) build -trimpath -o bin/bench ./cmd/bench

test:
	cd port && $(GO) test ./...

corpus:
	cd port && $(GO) test -run TestCorpusParity -v

image:
	docker build -t $(IMAGE) bench/py

oracle: image
	for f in testdata/corpus/*.md; do \
	  b=$$(basename $$f .md); \
	  docker run --rm -v "$$PWD:/work:ro" -w /work $(IMAGE) \
	    python bench/py/oracle.py "$$f" > "testdata/expected/$$b.out"; \
	done

bench: build image
	./bench/run.sh

charts:
	$(PY) scripts/charts.py

charts-check:
	$(PY) scripts/charts.py --check

charts-test:
	PYTHONDONTWRITEBYTECODE=1 $(PY) -m unittest discover -s tests -p 'test_charts.py'

verify: charts-check charts-test
	./verify.sh

clean:
	rm -f port/bin/zulipmd port/bin/bench
	rm -rf bench/results.json
