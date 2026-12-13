# Security Policy

Security issues should be handled with care, especially when a report may contain user data,
credentials, tokens or a working exploit.

## Sensitive reports

Do **not** post secrets, private user data, live credentials or a complete working exploit in a
public GitHub issue.

If GitHub private vulnerability reporting is enabled for this repository, use the repository's
**Security → Report a vulnerability** flow. Otherwise contact the maintainer privately and ask
for a channel before sending details.

## Useful report content

When safe to share, include:

- build number and the commit you built from;
- iOS version and device model;
- affected feature;
- minimal reproduction steps;
- expected vs. actual behaviour;
- whether user data, credentials or message contents may be affected.

## Secrets

The repository must never contain signing certificates, provisioning profiles, private keys,
account sessions or `api_id`/`api_hash` values. If you find any of these committed, report it
privately instead of opening a public issue.
