# AI Agent Platform

An autonomous multi-agent orchestration platform running on a low-RAM ARM server
(Odroid N2+, 3.7&nbsp;GB RAM). A control plane made of a dispatcher, a command-LLM
coordinator, an independent verifier, a permission broker and self-healing
watchdogs distributes work across parallel OpenHands agent chats — with strict
resource limits and an enforced read-only behaviour for productive topics.

> **Honesty principle:** this repository only describes what has actually been
> captured, observed, verified or implemented. Status markers
> (productive / tested / experimental / planned / not verified) are used
> consistently. Nothing here is invented or beautified. **Recorded: 2026-11-30.**

## Problem statement

Classic single-agent chats handle exactly one topic and then stop — leaving
parallel topics, follow-up work, result verification, resource exhaustion and
outages unsolved. This platform addresses exactly these five points on a
resource-constrained ARM server:

1. **Parallelism** instead of one chat: multiple topic-bound agents at once.
2. **Event-driven follow-up work** instead of polling timers (dispatcher).
3. **Verifiable results** instead of "it did something" (independent verifier).
4. **Resource protection** on 3.7&nbsp;GB RAM (dynamic parallelism limits).
5. **Self-healing** instead of manual intervention (watchdog escalation).

## Architecture overview

```
  User ──► Chat UI (agent-ui, :8790, nginx)
                  │
              agent-server (:8000)
   ┌──────────────┼──────────────────────┐
   │   Coordinator (Groq, JSON commands) │
   │   Continuous Dispatcher             │
   │   Production Keeper (min. 1 active) │
   │   Scheduler (SHADOW observation)    │
   └──────┬───────────────┬──────────────┘
          │ Verification  │ Permission
   oh-verifier (own      │ oh-broker (allowlist, own
   user, HMAC verdict)   │ user, Unix socket)
          │              │
   Resources: agent-parallel-guard (RAM/PSI → run limit)
   Watchdogs: system-health-watch (2 min), guards, reaper
```

Full Mermaid diagrams: [architecture/diagrams/](architecture/diagrams/).
Detailed layer description: [docs/architecture.md](docs/architecture.md).

## Engineering highlights

- **Event-driven dispatcher** with a persistent event queue, ACK and
  exponential backoff instead of wait timers.
- **Groq coordinator** with a strict JSON contract (`has_command/command/target`),
  channel filter and no-op cooldown.
- **Verifier with proven technical separation**: its own user `ohverify`, its
  own key, a Unix socket, HMAC-SHA256 and nonce/time-window protection.
- **Permission broker with an allowlist**: only approved units/packages/paths,
  no `shell=True`, nonce-replay protection.
- **Resource guard** measuring RAM (`/proc/meminfo`) and PSI (`/proc/pressure/*`).
- **Staged self-healing** with restart-loop protection.

## Agent orchestration

- One chat = one topic; follow-up work returns to the originating chat.
- The dispatcher starts the next `QUEUED` task as soon as the current one ends.
- The Production Keeper keeps (scheduled) at least one chat active.
- Delivery only counts as "delivered" once verification confirms it.
→ [docs/orchestration.md](docs/orchestration.md), [docs/agents.md](docs/agents.md)

## Resource management

RAM-based, dynamic parallelism limit; Production Keeper polling ~10&nbsp;s,
configurable target (default 4), CPU/RAM watchers. Large files go to the SSD
(`/mnt/ssd`, **ext4**), never to `/tmp` (tmpfs).
→ [docs/resource-management.md](docs/resource-management.md)

## Verification & security

- **Independent verifier**: verdicts `VERIFIED / VERIFICATION_FAILED /
  INCOMPLETE / NOT_TESTED`, HMAC-signed, replay-protected.
- **Permission broker**: allowlisted actions only, no free-form commands.
- **Read-only enforcement** on several layers — deliberately **not** via system
  prompt alone (see [docs/security-model.md](docs/security-model.md)).
→ [docs/verification.md](docs/verification.md), [docs/security-model.md](docs/security-model.md)

## Testing

CI (GitHub Actions) without the Odroid or any secrets: Markdown/link check,
secret scan, Python linting/syntax, isolated unit tests, Mermaid syntax check.
Reproducible on standard GitHub runners.
→ [docs/testing.md](docs/testing.md), [.github/workflows/](.github/workflows/), [tests/](tests/)

## Current limitations

- The platform **is a running production system**, not a turn-key framework for
  third parties; much of it is operator-specific configuration.
- The **agent parallel guard is reconstructed** (2026-11-30); long-term
  validation is still open.
- External alerting for watchdog intervention is not set up yet.
- A dedicated prompt-injection test for OTA/heating/HA-write paths is missing;
  the real boundary is currently the permission/user separation.
→ [docs/status.md](docs/status.md), [docs/reliability.md](docs/reliability.md), [docs/roadmap.md](docs/roadmap.md)

## Development status

As of 2026-11-30: coordinator, dispatcher, Production Keeper, health watch,
broker, verifier and resource guard are productive; the scheduler runs in
SHADOW mode. The full split between *productive / reference model / documented /
planned / not verified* is in
[docs/implementation-status.md](docs/implementation-status.md); a
self-assessment of project quality is in [docs/portfolio-review.md](docs/portfolio-review.md).

## Operator work vs. AI-generated code

This platform is the result of an **operator who designs, configures, operates,
integrates and reviews an AI agent system against technical criteria**. A
significant part of the implementation code was written by autonomous AI agents
(OpenHands), commissioned and supervised by the operator. This repository makes
that work **traceable** (architecture decisions: [docs/decisions/](docs/decisions/))
without claiming that AI-generated code counts as hand-written implementation.

## Documentation (English index)

Detail documents are in German (working language of the system) but their scope
is summarized here in English:

| Document | Scope |
|---|---|
| [docs/architecture.md](docs/architecture.md) | Layered architecture and components |
| [docs/orchestration.md](docs/orchestration.md) | Multi-agent orchestration, dispatcher, cooldowns |
| [docs/agents.md](docs/agents.md) | Agent conventions, delegation, roles |
| [docs/resource-management.md](docs/resource-management.md) | RAM guards, run limits, PSI |
| [docs/verification.md](docs/verification.md) | Independent verification, verdict states |
| [docs/security-model.md](docs/security-model.md) | Security boundaries, broker/verifier, negative tests |
| [docs/testing.md](docs/testing.md) | Test methodology (A reproducible / B observed / C open) |
| [docs/reliability.md](docs/reliability.md) | Watchdogs, recovery, failover evidence |
| [docs/implementation-status.md](docs/implementation-status.md) | Maturity matrix per component |
| [docs/status.md](docs/status.md) | Current operational status and alarms |
| [docs/roadmap.md](docs/roadmap.md) | Prioritized open work |
| [docs/evidence-index.md](docs/evidence-index.md) | Reproduction commands & evidence pointers |
| [docs/decisions/](docs/decisions/) | Architecture Decision Records (ADR-0001..0007) |
| [docs/technical-evidence/](docs/technical-evidence/) | Component evidence: broker, verifier, dispatcher, ... |
| [examples/](examples/) | Isolated reference models of the security contracts |
| [tests/](tests/) | Reproducible tests (CI: 85 tests, incl. security negative tests) |
| [architecture/diagrams/](architecture/diagrams/) | Mermaid diagrams (overview, lifecycle, dispatcher, verification, security, resources, recovery) |

## License & security

MIT — see [LICENSE](LICENSE). Security and responsible disclosure:
[SECURITY.md](SECURITY.md). Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).

**No production code, no secrets, no chat transcripts, no log dumps in this
repository.** The published examples are cleaned, isolated representations of
the real interfaces (tests/).
