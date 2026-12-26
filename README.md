# Certificate Expiration Monitor

Calculate certificate expiry status from an inventory of trusted metadata.

## Overview

- ISO timestamp parsing
- Days remaining
- Expired and soon-expiring classification

## Architecture

A pure analysis function consumes certificate records and an explicit reference date, making reports reproducible.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Input inventory is supplied locally. This prototype does not scan third-party systems.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
