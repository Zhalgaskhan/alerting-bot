# Alerting Bot - Monitoring & Alerting System

A production-ready Python bot that monitors Airflow DAGs, PostgreSQL databases, and other systems via Telegram notifications with structured reporting.

## 🎯 Overview

This bot provides:
- **Multi-system monitoring**: Airflow DAGs, PostgreSQL, Kafka (extensible)
- **Scheduled reporting**: Cron-based daily SLA reports via Telegram
- **Data persistence**: PostgreSQL backend for metrics and alerts
- **Docker-native**: Full Docker Compose orchestration for local and production deployments
- **YAML-driven configuration**: Easy config management without code changes

## 🚀 Quick Start

### Prerequisites

On your laptop (dev):

```bash
# Install Git, Docker Desktop (includes docker compose), Python (optional)
git --version
docker --version
docker compose version
```

### Get Telegram Credentials

1. Create a bot with [@BotFather](https://t.me/botfather) → copy `TELEGRAM_BOT_TOKEN`
2. Add bot to a group (recommended) or DM it, send any message
3. Open in browser:
   ```
   https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
   ```
   Find `"chat":{"id": ... }` → that's your `TELEGRAM_CHAT_ID`

### Local Setup & Run

1. **Clone and configure**:
   ```bash
   git clone <your_repo_url>
   cd alerting-bot
   cp .env.example .env
   # Edit .env with your Telegram credentials
   nano .env
   ```

2. **Start services**:
   ```bash
   docker compose up -d --build
   docker compose logs -f bot
   ```

   You should receive a Telegram message immediately (startup run) + daily at 09:00 (configured in `config/config.yml`).

3. **Stop**:
   ```bash
   docker compose down
   ```

## 📁 Project Structure

```
alerting-bot/
├── bot/                           # Bot application container
│   ├── Dockerfile                 # Python 3.12 slim image
│   ├── requirements.txt            # Dependencies: requests, PyYAML, APScheduler, psycopg2
│   └── app/
│       ├── main.py                # Entry point (scheduler, reporters, DB setup)
│       ├── core/                  # Config loading, logging utilities
│       ├── monitors/              # Monitor implementations (Airflow, Postgres, Kafka)
│       ├── storage/               # Metrics & alert storage layer
│       ├── notifier/              # Telegram notification logic
│       └── renderers/             # Report & message formatting
├── config/                        # Configuration files (committed to git)
│   ├── config.yml                 # Monitors, schedules, timezone
│   └── dags.yml                   # List of Airflow DAGs to track
├── docker-compose.yml             # PostgreSQL + Bot services
├── .env.example                   # Template (commit this)
├── .env                           # Secret tokens (DO NOT commit)
├── .gitignore                     # Excludes .env, __pycache__, etc.
└── README.md                      # This file
```

## ⚙️ Configuration

### `config/config.yml`

Defines monitors, schedules, timezone, and retention:

```yaml
timezone: "Asia/Almaty"
retention_days: 30

reports:
  daily_sla:
    enabled: true
    cron: "0 9 * * *"   # 09:00 UTC every day

monitors:
  airflow:
    enabled: true
    cron: "*/5 * * * *"   # Every 5 minutes
    params:
      base_url: "http://airflow-webserver:8080/api/v1"
      auth_type: "bearer"   # bearer|basic|none
      token_env: "AIRFLOW_API_TOKEN"
      lookback_minutes: 1440  # 24h
      max_failed_list: 15

  postgres:
    enabled: true
    cron: "*/2 * * * *"   # Every 2 minutes
    params:
      checks:
        - metric: "db_connections"
          sql: "select count(*)::int from pg_stat_activity"
        - metric: "long_running_queries"
          sql: |
            select count(*)::int from pg_stat_activity
            where state <> 'idle' and now() - query_start > interval '5 minutes'
```

### `config/dags.yml`

List of Airflow DAGs (grows to 300+):

```yaml
dags:
  - dag_id: dag_add_data_to_mongo_garage_servcontract
    owner: arman
    team: dwh
    critical: true
  - dag_id: vacuum_bloated_tables
    owner: dwh_admin
    team: infra
    critical: false
```

### `.env`

Local secrets (DO NOT commit):

```
TELEGRAM_BOT_TOKEN=123456:ABCDEF...
TELEGRAM_CHAT_ID=-1001234567890
AIRFLOW_API_TOKEN=xxx_if_needed
```

## 📊 Database Schema

Automatically created on startup in PostgreSQL:

```sql
CREATE SCHEMA observability;

CREATE TABLE observability.metric_point (
  ts            TIMESTAMPTZ NOT NULL,
  monitor_name  TEXT NOT NULL,
  metric_name   TEXT NOT NULL,
  value_num     DOUBLE PRECISION,
  value_text    TEXT,
  labels        JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE observability.alert_event (
  id            BIGSERIAL PRIMARY KEY,
  ts            TIMESTAMPTZ NOT NULL DEFAULT now(),
  alert_key     TEXT NOT NULL,
  monitor_name  TEXT NOT NULL,
  severity      TEXT NOT NULL,
  title         TEXT NOT NULL,
  message       TEXT NOT NULL
);
```

## 🔄 Workflow

1. **Docker Compose** starts PostgreSQL (with healthcheck) → Bot
2. **Bot startup**:
   - Ensures DB tables exist
   - Loads `config/config.yml` and `config/dags.yml`
   - Creates APScheduler with timezone from config
   - Sends initial report (handy for testing)
3. **Scheduled jobs**:
   - Cron-based monitors (Airflow every 5 min, Postgres every 2 min)
   - Daily SLA report at configured time
4. **Telegram messages**:
   - HTML-formatted structured reports
   - Real-time alerts (when implemented)

## 🛠 Development Guidelines

### Never edit files inside containers
- Change locally → commit → `docker compose up -d --build`

### .env is a secret
- Never commit `.env`
- Use `.env.example` for template

### Configs are source of truth
- All configs in `config/` are committed to git
- Changes to behavior → edit YAML files

## 📈 Next Steps (Phase 1 → Phase 2)

### Step A: Implement Airflow API Checks ⭐ Priority
- Count failed dagruns in last 24h
- For each failed DAG show: owner (from dags.yml) + error message (from API logs)
- Replace "TBD" in daily report

**Airflow auth needed**:
- Basic (user/pass) or Bearer token?
- Airflow API version? (most use `/api/v1`)

### Step B: Add Dedupe + Cooldown
- Prevent Telegram spam
- Alert deduplication window (e.g., 1 per DAG per 30 min)

### Step C: Add Kafka Monitoring
Either:
- Query Prometheus (best)
- Compute lag directly from consumer offsets (harder)

### Step D: Add Retention Job
- Daily delete metrics older than `retention_days`

## 🚢 Production Deployment

On the server:

```bash
# Install Docker Engine + Docker Compose + Git
sudo apt-get install docker.io docker-compose git

# Clone and run
git clone <your_repo_url>
cd alerting-bot
cp .env.example .env
nano .env   # Paste prod tokens

docker compose up -d --build
docker compose logs -f bot
```

## 📝 Troubleshooting

**"Connection refused" to PostgreSQL**:
- Check healthcheck: `docker compose ps`
- Ensure `depends_on` condition is `service_healthy`

**Telegram message not received**:
- Verify `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in `.env`
- Check bot logs: `docker compose logs bot`

**Config not loading**:
- Verify paths in `docker-compose.yml` volumes
- Check `config/` files exist and are valid YAML

## 📚 References

- [APScheduler Documentation](https://apscheduler.readthedocs.io/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [PostgreSQL Docker Image](https://hub.docker.com/_/postgres)
- [Docker Compose Specification](https://github.com/compose-spec/compose-spec)

## 📄 License

MIT License - Feel free to fork and modify.

---

**Questions?** Check Phase 1 requirements in `config/config.yml` or logs: `docker compose logs bot --tail 50`
