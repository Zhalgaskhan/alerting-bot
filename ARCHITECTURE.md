# 📐 Architecture & Design Guide

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    ALERTING BOT SYSTEM                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Airflow    │  │  PostgreSQL  │  │    Kafka     │     │
│  │   (Remote)   │  │   (Remote)   │  │   (Remote)   │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                 │                 │               │
│         └─────────────────┼─────────────────┘               │
│                           │ HTTP/SQL/API                    │
│                           ▼                                 │
│         ┌───────────────────────────────────┐              │
│         │   ALERTING BOT CONTAINER          │              │
│         │  (Python 3.12)                    │              │
│         │                                   │              │
│         │  bot/app/main.py                  │              │
│         │  ├─ APScheduler (Cron engine)     │              │
│         │  ├─ Config loader (YAML)          │              │
│         │  ├─ Monitors (pluggable)          │              │
│         │  ├─ Storage layer (DB)            │              │
│         │  ├─ Notifier (Telegram)           │              │
│         │  └─ Renderers (HTML formatting)   │              │
│         │                                   │              │
│         │  bot/app/monitors/                │              │
│         │  ├─ airflow.py (Phase 1)          │              │
│         │  ├─ postgres.py (current)         │              │
│         │  └─ kafka.py (Phase 2)            │              │
│         │                                   │              │
│         │  bot/app/storage/                 │              │
│         │  ├─ metrics.py                    │              │
│         │  └─ alerts.py                     │              │
│         │                                   │              │
│         └──────────────┬────────────────────┘              │
│                        │                                    │
│         ┌──────────────┴────────────────────┐              │
│         │                                   │              │
│         ▼                                   ▼              │
│  ┌─────────────────────┐        ┌────────────────────┐   │
│  │  POSTGRES DATABASE  │        │  TELEGRAM API      │   │
│  │  (Observability)    │        │  (Notifications)   │   │
│  │                     │        │                    │   │
│  │  observability.*    │        │  sendMessage       │   │
│  │  ├─ metric_point    │        │  parseMode: HTML   │   │
│  │  └─ alert_event     │        │                    │   │
│  └─────────────────────┘        └────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. **Main Entry Point** (`bot/app/main.py`)

```python
main()
├─ ensure_tables()           # Create DB schema
├─ load_yaml(config.yml)     # Parse configuration
├─ BlockingScheduler()       # Create APScheduler
├─ add_job(run_daily_report) # Schedule daily 09:00
├─ run_daily_report()        # Startup report (immediate)
└─ sched.start()             # Block on scheduler
```

### 2. **Configuration** (`config/config.yml`)

```yaml
timezone              # Global timezone for cron expressions
retention_days        # Metrics cleanup window
reports               # Report definitions (daily_sla)
monitors              # Monitor configs (airflow, postgres, kafka)
  └─ cron            # Cron trigger for each monitor
  └─ params          # Monitor-specific parameters
```

### 3. **Monitors** (`bot/app/monitors/`)

**Current (Phase 0)**:
- `postgres.py`: Query database metrics
  - db_connections
  - long_running_queries
  - Custom SQL checks

**Phase 1 - Airflow Monitor**:
- `airflow.py`: Query Airflow REST API
  - Failed dagruns (last 24h)
  - Per-DAG owner from `config/dags.yml`
  - Error messages from API logs
  - Auth: bearer token or basic auth

**Phase 2**:
- `kafka.py`: Monitor Kafka lag
  - Consumer offsets vs topic end
  - Lag per partition

### 4. **Storage Layer** (`bot/app/storage/`)

**Database schema**:
```sql
-- Metrics (time-series)
metric_point(ts, monitor_name, metric_name, value_num, value_text, labels)

-- Alerts (events)
alert_event(id, ts, alert_key, monitor_name, severity, title, message)
```

**Functions**:
- `save_metric(monitor, metric_name, value)`
- `save_alert(monitor, severity, title, message)`
- `query_metrics(monitor, metric_name, last_n_hours)`
- `cleanup_old_metrics(retention_days)`

### 5. **Notifier** (`bot/app/notifier/`)

```python
TelegramNotifier:
├─ send_message(text)        # Plain text
├─ send_formatted(sections)  # HTML report
└─ retry_logic()             # Exponential backoff
```

### 6. **Renderers** (`bot/app/renderers/`)

```python
ReportRenderer:
├─ render_daily_sla()        # Daily report with all monitors
├─ render_alert()            # Single alert notification
└─ html_format()             # Telegram HTML <b>, <code>, <pre>
```

## Data Flow

### Daily Report Generation

```
1. APScheduler trigger (09:00 daily)
   ↓
2. run_daily_report()
   ├─ load_yaml(config.yml)
   ├─ load_yaml(dags.yml)
   ├─ For each enabled monitor:
   │  └─ run_postgres_checks(cfg)
   │     └─ query_postgres(sql)
   │        └─ save_metric()
   ├─ render_report([sections])
   │  └─ format HTML blocks
   └─ tg_send(token, chat_id, html_msg)
      └─ POST /sendMessage to Telegram API
         ↓
      📱 Notification received in Telegram
```

### Monitor Execution (Phase 1 - Airflow)

```
1. APScheduler trigger (every 5 minutes)
   ↓
2. run_airflow_monitor()
   ├─ load config (base_url, token, lookback_minutes)
   ├─ GET /dags (list all)
   ├─ For each DAG:
   │  ├─ GET /dags/{dag_id}/dagRuns
   │  │  └─ Filter last 24h, failed status
   │  ├─ For each failed run:
   │  │  ├─ Get owner from dags.yml
   │  │  ├─ GET /dags/{dag_id}/dagRuns/{run_id}/taskInstances
   │  │  │  └─ Extract error log
   │  │  └─ save_alert(monitor="airflow", severity, title, message)
   │  └─ Dedupe alerts (prevent spam)
   └─ Return aggregated stats
```

## Execution Timeline

### Startup (docker compose up)

```
t=0s:   PostgreSQL starts
t=3s:   PostgreSQL healthcheck passes
t=4s:   Bot container starts
t=5s:   ensure_tables() creates schema + tables
t=6s:   load_yaml(config.yml) and load_yaml(dags.yml)
t=7s:   APScheduler initialized with timezone from config
t=8s:   run_daily_report() - IMMEDIATE (for testing)
        └─ Telegram message sent immediately ✓
t=9s:   Scheduler awaits next cron trigger
t=N:    Next trigger at 09:00 or next monitor cron
```

### Cron Schedule Example

```
00:00  ├─ Retention cleanup (Phase 2)
00:01  │
...
02:00  ├─ Long-running queries check
02:02  ├─ PostgreSQL checks (*/2 cron)
02:04  ├─ PostgreSQL checks
...
05:00  ├─ Airflow monitor (*/5 cron)
05:05  ├─ Airflow monitor
...
09:00  ├─ DAILY SLA REPORT ← Full report with all sections
       │
15:00  ├─ ...more checks...
```

## Extension Points

### Add a New Monitor

1. **Create monitor file**: `bot/app/monitors/mymonitor.py`
   ```python
   def run_mymonitor_check(cfg: dict) -> dict:
       # Return: {"metric_name": value, ...}
       pass
   ```

2. **Register in config**: `config/config.yml`
   ```yaml
   monitors:
     mymonitor:
       enabled: true
       cron: "*/10 * * * *"
       params:
         api_url: "..."
   ```

3. **Add job in main.py**:
   ```python
   if cfg["monitors"]["mymonitor"]["enabled"]:
       sched.add_job(run_mymonitor_check, CronTrigger.from_crontab(...))
   ```

### Add a New Report Section

1. **Implement data collection**:
   ```python
   stats = run_mymonitor_check(cfg)
   ```

2. **Format section**:
   ```python
   my_body = "\n".join([
       f"{'Metric A':<22}: {stats.get('A')}",
       f"{'Metric B':<22}: {stats.get('B')}",
   ])
   ```

3. **Add to report**:
   ```python
   msg = render_report([
       ("📊 MY MONITOR", my_body),
       ...
   ])
   ```

## Performance Considerations

### Database
- **Connection pooling**: Direct connections (no pooling yet) - Phase 2 upgrade
- **Indexing**: Add indexes on `ts`, `monitor_name`, `metric_name` for queries
- **Retention**: Auto-cleanup on retention_days schedule

### Telegram API
- **Rate limits**: ~30 requests/second (not an issue for this use case)
- **Timeout**: 20 seconds per request (hardcoded, adjust if needed)
- **Retry**: No built-in retry (implement in Phase 2)

### Scheduler
- **APScheduler**: Blocking scheduler (no threading issues)
- **Overlap prevention**: Jobs that take >X seconds might overlap
- **Timezone safety**: All cron times in configured timezone

## Security

### Secrets Management
- ✅ `.env` excluded from git
- ✅ Environment variables via docker-compose.yml
- ⚠️ Consider: HashiCorp Vault for production

### API Authentication
- ✅ Telegram API protected by token
- ✅ Airflow auth support (bearer/basic)
- ⚠️ TODO: Validate SSL certificates for remote APIs

### Database
- ✅ Unique user (not root) in PostgreSQL
- ✅ Separate schema (observability)
- ⚠️ TODO: Connection string encryption

## Scaling Considerations

### Current Limits (Phase 0)
- Single bot instance
- Single scheduler
- ~300 DAGs = ~3KB per report

### Phase 2 - Distributed
- Multiple bot instances (one master scheduler, others read-only)
- Separate monitor jobs (external workers)
- Message queue for notifications (RabbitMQ, Redis)

---

**Next Architecture Update**: When Airflow monitoring is implemented (Phase 1)
