# GarageTrack

GarageTrack is an open-source vehicle maintenance tracker. It is being built to
help people keep vehicle information, maintenance history, reminders, and
expenses organized in one place.

## Project objectives

- Keep a simple record of the vehicles you own.
- Track maintenance items, service history, and related expenses.
- Support reminders for recurring maintenance.
- Make vehicle records easy to access through a REST API.

This repository currently contains the initial FastAPI service, a SQLite-backed
vehicle API, and a health check. Maintenance tracking features are planned.

## Getting started

Requires Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive API
documentation is at `http://127.0.0.1:8000/docs`.

By default, GarageTrack stores data in `garage_track.db` in the current
directory. Set `GARAGETRACK_DATABASE` to use a different SQLite file.

## API

- `GET /health` — service health
- `POST /vehicles` — create a vehicle (`make`, `model`, and `year`)
- `GET /vehicles` — list vehicles
- `GET /vehicles/{vehicle_id}` — retrieve one vehicle

## Tests

```bash
python -m pytest
```

## License

GarageTrack is distributed under the Apache License, Version 2.0. See
[LICENSE](LICENSE) for details.
