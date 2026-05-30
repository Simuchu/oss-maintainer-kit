# Publishing Checklist

Use this checklist before making the repository public.

## Local checks

```bash
make test
make scan
make application
```

Expected baseline:

- tests pass;
- maintainer report has no high-severity findings;
- generated application packet contains only truthful TODO fields that need public evidence.

## GitHub setup

- Create a public repository.
- Push the initial code.
- Confirm GitHub Actions runs successfully.
- Enable private vulnerability reporting if available.
- Add repository topics:
  - `open-source`
  - `maintainer-tools`
  - `developer-tools`
  - `codex`
  - `security`

## Before applying to Codex for Open Source

- Add the public GitHub URL to `codex-oss-application.md`.
- Replace every TODO with public, verifiable evidence.
- Publish at least one tagged release.
- Open a few real issues for roadmap items and close at least one maintenance PR.
- Do not claim adoption until there is visible adoption.

