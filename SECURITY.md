# Security Policy

## Responsible disclosure

This repository documents a **private, running platform**. Please report
security-relevant findings (e.g. weaknesses in the allowlist or verifier
description, problems in the security model) **privately** — do not publish
details in public issues while the affected part has not been updated.

Contact path: private GitHub upload to the owner (Repository settings →
Security Advisories) or a direct message to the operator.

## What applies here

- **Never commit secrets to this repository.** No tokens, API keys, passwords,
  private keys, private IP addresses, private hostnames, chat transcripts, full
  databases or production logs.
- Published examples are **isolated representations** of the real interfaces;
  they contain no connection data to the real system.
- The **actual** security boundaries of the platform are described in
  [docs/security-model.md](docs/security-model.md), including known limits
  (e.g. no fully tested prompt-injection defence case for OTA/heating; the
  current boundary is the user/permission separation).

## Bug bounty

No bug bounty program is offered.
