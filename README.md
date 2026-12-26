# Certificate Expiration Monitor

An expiry inventory is more useful when it communicates which renewals are overdue and which need planning. The project simulates these decisions from deliberately fixed certificate dates.

[![Tests](https://github.com/Ykpern/certificate-expiration-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/certificate-expiration-monitor/actions/workflows/tests.yml)

## A renewal queue for a fixed date

On the fixture's reference date, one record is expired, one within a 30-day window and one outside it. The renewal planner prioritizes the first two and exposes their computed deadlines.

| Evidence in report | Observed value |
| --- | --- |
| Core expiry categories (`counts`) | `{"expired": 1, "expiring": 1, "ok": 1}` |
| Renewals requiring immediate review (`engineering_analysis.immediate`) | `2` |
| Ordered dates and priority records (`engineering_analysis.renewals`) | 3 items; first: `{"name": "old", "days_remaining": -1.0, "priority": "expired", "renew_by": "2025-12-01T00:00:00+00:00"}` |

`now` fixes the reference time, `threshold` is a day count, and `certificates` contains names and `not_after` timestamps.

Input from [`examples/scenario.json`](examples/scenario.json):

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

## Make the clock an input

The inspector parses expiration timestamps relative to a supplied clock. Its report groups expiry states; the renewal planner computes a deadline by subtracting the configured threshold and orders records by remaining days so the earliest items appear first.

Passing an explicit reference timestamp keeps expiration checks reproducible. The deadline is derived from `not_after` and the warning window; it is not a certificate-authority renewal request.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`certificate_inspector.py`](certificate_inspector.py) | Classify expiration state | `inspect` |
| [`certificate_report.py`](certificate_report.py) | Ordered renewal inventory (scenario orchestration) | `base_run`, `run` |
| [`renewal_planner.py`](renewal_planner.py) | Compute renewal deadlines | `analyze` |

## Boundaries of the checks

The example uses supplied metadata; it does not discover live services, obtain certificates or renew them.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/certificate-expiration-monitor.git
cd certificate-expiration-monitor
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Verification and regression cases

[`test_renewal_planner.py`](test_renewal_planner.py) checks the sample invariants, including:

```python
self.assertEqual(report['immediate'], 2)
self.assertEqual(report['renewals'][0]['priority'], 'expired')
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_certificate_inspector.py
python test_certificate_report.py
python test_server.py
python test_renewal_planner.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Move the reference date and observe an upcoming certificate transition to the overdue category.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
