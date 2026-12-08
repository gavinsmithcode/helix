# Helix

Real-time systematic trading platform: event-driven pipeline, pre-trade risk controls, live dashboard and parallel backtesting.

[![CI](https://github.com/gavinsmithcode/helix/actions/workflows/ci.yml/badge.svg)](https://github.com/gavinsmithcode/helix/actions/workflows/ci.yml)

> **Paper trading only.** Helix never sends orders to a real market, and nothing here is investment advice.
> The project is about the engineering and the risk controls, not about making money.

## Status

| Milestone | Status |
| --- | --- |
| M1 Data spine | in progress: tooling, local infrastructure and CI done |
| M2 Strategies and risk | not started |
| M3 Broker, portfolio, reconciliation | not started |
| M4 API and dashboard | not started |
| M5 Backtester and Ray | not started |
| M6 Deploy, observe, explain | not started |

## Quick start

Requirements: Docker, [uv](https://docs.astral.sh/uv/), make.

```bash
make setup             # .env, Python 3.12 environment, git hooks
make up                # Redpanda, Console, TimescaleDB, Redis
make check             # lint, type-check, unit tests
make test-integration  # checks the services are healthy
```

Run `make` on its own to list every command.

| Service | Address |
| --- | --- |
| Redpanda (Kafka API) | `localhost:19092` |
| Redpanda Console | http://localhost:8080 |
| TimescaleDB (Postgres) | `localhost:5432` |
| Redis | `localhost:6379` |

## Engineering standards

- **Typed:** mypy in strict mode across all code and tests
- **Tested:** unit tests, property-based tests (hypothesis) and integration tests against real services
- **Checked on every commit:** pre-commit runs Ruff, mypy and secret detection
- **Checked on every pull request:** CI runs lint, types and unit tests, and starts the real infrastructure for integration tests; `main` only accepts green pull requests
- **Exact amounts:** prices and sizes use `Decimal`, never `float`

## Repository layout

```
apps/        deployable services (ingestor, risk service, dashboard, ...)
packages/    shared libraries (helix_core: event schemas and domain logic)
infra/       Docker Compose; later Terraform and Kubernetes
evals/       evaluation datasets and results
tests/       unit and integration tests
docs/adr/    architecture decision records
```

## Design decisions

Each significant decision is recorded in [`docs/adr/`](docs/adr/):

1. [Record architecture decisions](docs/adr/0001-record-architecture-decisions.md)
2. [Use Redpanda as the event bus](docs/adr/0002-use-redpanda-as-the-event-bus.md)
