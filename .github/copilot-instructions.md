<!-- Alerting Bot - Monitoring System Configuration -->

# Alerting Bot - Development Instructions

This is a Python-based monitoring bot that tracks Airflow DAGs, PostgreSQL metrics, and sends Telegram notifications.

## Project Type: Python Docker Application

- **Language**: Python 3.12
- **Framework**: APScheduler, PyYAML, psycopg2, requests
- **Runtime**: Docker Compose (PostgreSQL + Bot)
- **Config**: YAML-driven (no hardcoded values)

## Development Workflow

### Key Principles

1. **Never edit inside containers** → Change locally → `docker compose up -d --build`
2. **YAML is source of truth** → All behavior configs in `config/`
3. **Secrets in `.env`** → Never commit, use `.env.example` template
4. **Database auto-setup** → Schemas/tables created on startup

### Local Development

```bash
# Start services
docker compose up -d --build
docker compose logs -f bot

# View real-time logs
docker compose logs --tail 50 bot

# Stop
docker compose down
```

### Adding Features

1. **New monitor**: Add to `config/config.yml` → implement in `bot/app/monitors/`
2. **New config options**: Update `config/config.yml` → reference in `main.py`
3. **Database changes**: Modify DDL in `ensure_tables()` in `main.py`
4. **Dependencies**: Update `bot/requirements.txt` → rebuild: `docker compose up -d --build`

## File Organization

| Path | Purpose |
|------|---------|
| `bot/app/main.py` | Entry point, scheduler, report logic |
| `bot/app/core/` | Config, logging, utilities |
| `bot/app/monitors/` | Airflow, Postgres, Kafka implementations |
| `bot/app/storage/` | Metric/alert persistence |
| `bot/app/notifier/` | Telegram API wrapper |
| `bot/app/renderers/` | HTML report formatting |
| `config/config.yml` | Monitors, schedules, timezone |
| `config/dags.yml` | DAG list (source of truth) |
| `docker-compose.yml` | Services definition |
| `.env.example` | Template (commit this) |
| `.env` | Secrets (DO NOT commit) |

## Next Steps

### Phase 1 (Current)

- ✅ Basic scheduler + Telegram formatting
- ✅ PostgreSQL monitoring (db_connections, long_running_queries)
- ✅ YAML config + DAG list
- ⏳ Airflow API integration (replace "TBD" in reports)

### Phase 2

- Dedupe + alert cooldown (prevent spam)
- Kafka lag monitoring (via Prometheus or consumer offsets)
- Retention job (auto-cleanup old metrics)
- Advanced error context (log retrieval from Airflow)

## Important Notes

- **Timezone**: Set in `config/config.yml`, defaults to "Asia/Almaty"
- **Cron format**: Standard Unix cron (handled by APScheduler)
- **Airflow auth**: Need to specify bearer token or basic auth in next phase
- **Production**: Same `docker-compose.yml`, just different `.env` tokens

## Resources

- APScheduler: https://apscheduler.readthedocs.io/
- Telegram Bot API: https://core.telegram.org/bots/api
- PostgreSQL Docker: https://hub.docker.com/_/postgres
- See README.md for full documentation
