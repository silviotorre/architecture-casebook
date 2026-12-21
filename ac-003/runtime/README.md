# AC-003 | Can operators still see progress while logging stalls?

Synthetic runtime study · 21 December 2026

One Python producer sends OTLP/HTTP to Alloy. Three independent HTTP exporters serve Prometheus, Loki and Tempo. Grafana provisions three data sources. Every readback goes through Grafana's authenticated proxy. In Explore use PromQL `tile_progress`, LogQL `{service_name="tiles"}` and Tempo trace ID lookup (run prefix plus the batch number in 16 lowercase hex digits).

## Repeat with Docker Compose v2 and Python 3.11+

Use an isolated, disposable local host with free ports 3000 and 4318. Run from this directory. The project name is ac003trial. Start with a fresh project and no other producers. The receiver accepts unauthenticated synthetic input on loopback. Keep the lab private. Use a new local password each time.

PowerShell
```powershell
$env:GF_SECURITY_ADMIN_PASSWORD = [guid]::NewGuid().ToString("N")
docker compose up -d
python trial.py
docker compose logs alloy
docker compose down -v
```

Bash
```bash
export GF_SECURITY_ADMIN_PASSWORD="$(python3 -c 'import secrets; print(secrets.token_hex(20))')"
docker compose up -d
python3 trial.py
docker compose logs alloy
docker compose down -v
```

Inspect Grafana at http://127.0.0.1:3000 as admin before teardown. If interrupted during the stall, run `docker compose unpause loki`. Teardown removes this project's volumes. Save report.json before repeating. The driver returns a failure for missing progress at a probe, missing trace responses or a mismatch in the final log IDs or count. Startup and transport errors may stop it before writing a report.

## Measurement contract

One batch per second. Each contains one gauge, one span and 20 log records with alternating 2,048 and 80 padding bytes. Six baseline batches precede twelve with Loki paused and twelve after resume. Progress is queried about 700 ms after the scheduled send. Log queries are skipped during the pause. Trace IDs are queried individually at the end. Rows contain phase, batch, observed gauge, distinct visible log IDs and elapsed phase seconds at the end of the probe. A null count means unobserved.

Compose captures Docker stats before and after each phase. These samples add time between phases. The bundled run used process snapshots instead. Do not equate container working sets with RSS. See [results](RESULTS.md) for the decision and limitations.
