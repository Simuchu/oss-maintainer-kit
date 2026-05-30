# Security Policy

Maintainer Mate scans local repositories and prints possible security-sensitive
signals. It may report false positives.

## Reporting a vulnerability

Please open a private security advisory on GitHub or contact the maintainer
directly if private reporting is not available.

Include:

- affected version or commit;
- operating system and Python version;
- reproduction steps;
- expected and actual behavior;
- whether sensitive data may have been exposed.

## Scope

In scope:

- accidental disclosure by the scanner;
- unsafe handling of repository paths;
- incorrect recommendations that could expose secrets.

Out of scope:

- vulnerabilities in a repository being scanned;
- false positives in heuristic findings;
- issues requiring network access, because the default CLI does not use it.

