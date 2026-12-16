# Security policy

## Reporting a problem

If you find a security issue, such as an unsafe dependency or a way to make the pipeline run untrusted code, please report it privately through [GitHub's private vulnerability reporting](https://github.com/ShazMoghaddam/global-aviation-in-charts/security/advisories/new) rather than opening a public issue.

You can expect a reply within a week.

## Secrets

The pipeline needs no secrets: every source is open and needs no API key. Keep any local settings in a git-ignored `.env` file, never in commits.

## Supported versions

Only the latest version on `main` is supported.
