# Issue Drafts

These are honest starter issues for the public repository.

## Issue 1

Title:

```text
Add configurable ignore patterns
```

Labels:

```text
enhancement, good first issue
```

Body:

```markdown
Maintainers should be able to exclude generated directories, vendored code, fixtures, and project-specific files from scans.

Acceptance criteria:

- Add support for a local config file.
- Document the config format.
- Add tests for ignored paths.
```

## Issue 2

Title:

```text
Add GitHub Actions annotation output
```

Labels:

```text
enhancement
```

Body:

```markdown
The scanner currently writes Markdown and JSON. A GitHub Actions annotation format would make CI findings easier to review in pull requests.

Acceptance criteria:

- Add an `annotations` output format or CI-friendly mode.
- Include file and line locations where available.
- Add tests for high, medium, and low severity findings.
```

## Issue 3

Title:

```text
Add release checklist generator
```

Labels:

```text
enhancement, release
```

Body:

```markdown
Maintainers often repeat release checks manually. Maintainer Mate should generate a concise release checklist from detected project metadata.

Acceptance criteria:

- Detect package metadata, changelog, CI, and test hints.
- Render a Markdown release checklist.
- Include missing evidence and blocking risks.
```

## Issue 4

Title:

```text
Reduce false positives in test fixtures
```

Labels:

```text
bug, scanner
```

Body:

```markdown
Secret-like fixture strings are useful for scanner tests, but real projects may also have safe fixtures. The scanner should support explicit allow comments or config-based test fixture exclusions.

Acceptance criteria:

- Document the current allow-comment behavior.
- Add tests for allowed secret-like fixture lines.
- Keep default behavior conservative for real source files.
```

