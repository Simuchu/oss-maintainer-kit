.PHONY: test scan application

test:
	PYTHONPATH=src python -m unittest discover -s tests

scan:
	PYTHONPATH=src python -m maintainer_mate scan . --format markdown --output maintainer-report.md

application:
	PYTHONPATH=src python -m maintainer_mate application . --output codex-oss-application.md

