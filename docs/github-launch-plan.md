# GitHub Launch Plan

Use this once a public GitHub repository exists.

## Recommended repository

- Name: `oss-maintainer-kit`
- Description: `Local-first repository health reports and Codex-ready maintenance packets for open-source maintainers.`
- Visibility: public
- Topics: `open-source`, `maintainer-tools`, `developer-tools`, `codex`, `security`, `python`

## Push commands

Replace `YOUR_GITHUB_USERNAME` with your GitHub username.

```bash
cd "/Users/jiangyongchu/Desktop/2026/节点搭建/oss-maintainer-kit"
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/oss-maintainer-kit.git
git push -u origin main
git push origin v0.1.0
```

## Release v0.1.0

Title:

```text
v0.1.0 - Local maintainer readiness reports
```

Body:

```markdown
Initial public release of Maintainer Mate.

Highlights:

- Local repository scanner for maintainer assets, ecosystem hints, test hints, release hints, and risk signals.
- Markdown and JSON output.
- Codex for Open Source application packet draft generator.
- GitHub Actions CI, issue templates, PR template, Dependabot, security policy, and contribution guide.
- Standard-library test suite with no runtime dependencies.
```

## First public issues

Open the issues in [docs/issue-drafts.md](issue-drafts.md). These create a visible, honest roadmap without pretending the project already has adoption.

## Evidence target before applying

Apply after these are true:

- GitHub Actions has passed on `main`.
- `v0.1.0` is published as a GitHub release.
- At least 3 roadmap issues are open.
- At least 1 maintenance PR is merged.
- The application packet has a real GitHub URL and no fake adoption metrics.

