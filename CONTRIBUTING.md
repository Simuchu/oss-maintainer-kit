# Contributing

Thanks for helping improve Maintainer Mate.

## Development setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Good first contributions

- Add a detector for a common project ecosystem.
- Improve report wording with clearer maintainer language.
- Add tests for edge cases in repository scanning.
- Add examples of safe, evidence-based application packets.

## Pull request checklist

- Keep the CLI local-first.
- Avoid network calls unless the feature is explicitly optional.
- Do not add telemetry.
- Add or update tests when changing scanner behavior.
- Keep generated application text honest and evidence-based.
