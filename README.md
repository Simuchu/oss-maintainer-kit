# Maintainer Mate

Maintainer Mate is a local-first CLI that turns a public repository into a practical
maintenance packet: project health checks, risk signals, missing maintainer assets,
release-readiness notes, and Codex-ready task prompts.

It is built for open-source maintainers who want a repeatable way to triage a repo
before asking Codex, contributors, or reviewers to help.

## Why this exists

Open-source maintainers often repeat the same hidden work:

- check whether a repository has the expected governance files;
- find TODO/FIXME debt before releases;
- review security-sensitive files and accidental secret patterns;
- prepare issue triage, PR review, changelog, and release tasks;
- explain why a project needs maintainer automation support.

Maintainer Mate packages those steps into one local command. It does not send code
to a server and has no runtime dependencies.

## Install

From a checkout:

```bash
python -m pip install -e .
```

Or run directly:

```bash
PYTHONPATH=src python -m maintainer_mate scan /path/to/repo
```

## Quick start

Generate a Markdown report for a repository:

```bash
maintainer-mate scan /path/to/repo --format markdown --output maintainer-report.md
```

Generate JSON for automation:

```bash
maintainer-mate scan /path/to/repo --format json
```

Create a Codex for Open Source application packet draft:

```bash
maintainer-mate application /path/to/repo --output codex-oss-application.md
```

Run the project test suite:

```bash
python -m unittest discover -s tests
```

## What it checks

- Maintainer assets: `README`, `LICENSE`, `CONTRIBUTING`, `SECURITY`,
  `CHANGELOG`, issue templates, PR template, CI workflows, Dependabot.
- Build and test hints across Python, Node.js, Go, Rust, Java, Docker, and shell projects.
- Release-readiness signals such as tags, changelog, and packaging metadata.
- Risk signals: TODO/FIXME debt, suspicious secret-like assignments, private keys,
  local client configs, generated artifacts, large binary-ish files.
- Codex-ready prompts for issue triage, PR review, release notes, security review,
  and documentation cleanup.

## Example

```bash
maintainer-mate scan . --format markdown
```

The output is intentionally concise enough to paste into an issue, PR, release
checklist, or Codex session.

## Honesty policy

This tool helps prepare professional open-source materials. It does not invent
stars, downloads, adoption, maintainer status, or security claims. Application
drafts include placeholders where real evidence is required.

## Roadmap

See [docs/roadmap.md](docs/roadmap.md).

## Publishing checklist

See [docs/publishing-checklist.md](docs/publishing-checklist.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

See [SECURITY.md](SECURITY.md).

## License

MIT
