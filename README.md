# Certificate Expiration Monitor

[![Tests](https://github.com/Ykpern/certificate-expiration-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/certificate-expiration-monitor/actions/workflows/tests.yml)

An expiry inventory is more useful when it communicates which renewals are overdue and which need planning. The project simulates these decisions from deliberately fixed certificate dates.

## How it works

The inspector parses expiration timestamps relative to a supplied clock. Its report groups expiry states; the renewal planner computes a deadline by subtracting the configured threshold and orders records by remaining days so the earliest items appear first.

### Renewal priority calculation

Each synthetic certificate is classified relative to the supplied clock and a renewal deadline, then the schedule is ordered by expiry proximity.

```mermaid
flowchart TD
    A["Certificate dates and threshold"] --> B["Parse reference clock and expiry"]
    B --> C["Calculate remaining days and renewal deadline"]
    C --> D{"Expiry has passed?"}
    D -->|Yes| E["Priority: expired"]
    D -->|No| F{"Renewal deadline reached?"}
    F -->|Yes| G["Priority: due"]
    F -->|No| H["Priority: scheduled"]
    E --> I["Append certificate renewal record"]
    G --> I
    H --> I
    I --> J{"More certificates?"}
    J -->|Yes| B
    J -->|No| K["Sort by days remaining"]
    K --> L["Renewal schedule and immediate count"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/certificate-expiration-monitor.git
cd certificate-expiration-monitor
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`now` fixes the reference time, `threshold` is a day count, and `certificates` contains names and `not_after` timestamps.

| Field | Shape in the fixture |
| --- | --- |
| `now` | string |
| `threshold` | integer |
| `certificates` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "now": "2026-01-01T00:00:00Z",
  "threshold": 30,
  "certificates": [
    {
      "name": "old",
      "not_after": "2025-12-31T00:00:00Z"
    },
    {
      "name": "soon",
      "not_after": "2026-01-15T00:00:00Z"
    },
    {
      "name": "later",
      "not_after": "2026-06-01T00:00:00Z"
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `counts` | Core expiry categories | `{"expired": 1, "expiring": 1, "ok": 1}` |
| `engineering_analysis.immediate` | Renewals requiring immediate review | `2` |
| `engineering_analysis.renewals` | Ordered dates and priority records | 3 items; first: `{"name": "old", "days_remaining": -1.0, "priority": "expired", "renew_by": "2025-12-01T00:00:00+00:00"}` |

The `engineering_analysis` section comes from `renewal_planner.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Move the reference date and observe an upcoming certificate transition to the overdue category.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`certificate_inspector.py`](certificate_inspector.py) | Classify expiration state. |
| [`certificate_report.py`](certificate_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`renewal_planner.py`](renewal_planner.py) | Compute renewal deadlines. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `renewal_planner.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_renewal_planner.py`](test_renewal_planner.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['immediate'], 2)
self.assertEqual(report['renewals'][0]['priority'], 'expired')
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_certificate_inspector.py
python test_certificate_report.py
python test_server.py
python test_renewal_planner.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The example uses supplied metadata; it does not discover live services, obtain certificates or renew them.
