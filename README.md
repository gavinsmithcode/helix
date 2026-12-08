## Quick start

Requirements: Docker, [uv](https://docs.astral.sh/uv/), make.

```bash
make setup   # .env and the Python environment
make up      # Redpanda, Console, TimescaleDB, Redis
make check   # lint, type-check, unit tests
```

Run `make` on its own to list every command.
