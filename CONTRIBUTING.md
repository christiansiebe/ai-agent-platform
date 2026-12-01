# Contributing

This repository documents a **running, operator-specific AI agent platform**. It
is not a typical open-source codebase for third parties. Before you submit
changes:

## Principles

1. **Only verified material.** Do not write statements that are not backed by a
   verifiable source (code, run, log, measurable result). Every status marker
   (productive / tested / experimental / planned / not verified) must be
   reproducible.
2. **No secrets.** No tokens, keys, passwords, private IP addresses, private
   hostnames, chat transcripts, full databases or logs.
3. **No copying** of firmware or projects from other repositories (in particular
   no `esp32-IR` content) into this repository.
4. **Honest labelling of AI-generated code.** If example snippets were produced
   by an AI agent, note that in the context.

## Workflow

1. Describe the issue/intent (what, why, which evidence).
2. Create a branch and commit changes in small, meaningful commits.
3. Run the local checks from `tests/` and the secret scan before every commit
   (see [docs/testing.md](docs/testing.md)).
4. Open a pull request referencing the evidence source (path/log).

## Definition of Done

- [ ] Every new technical statement has evidence.
- [ ] No secrets or private data are introduced.
- [ ] `python3 tests/linkcheck.py`, `python3 tests/secretscan.py` and
      `python3 tests/runtests.py` pass.
