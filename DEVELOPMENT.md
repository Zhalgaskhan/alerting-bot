# 👨‍💻 Development Workflow Guide

## Local Development Environment

### Prerequisites
- Windows PowerShell
- Docker Desktop (includes Docker Compose)
- Git
- Python 3.12+ (optional, for local testing)
- VS Code (recommended)

### Initial Setup

```bash
# Open project in VS Code
cd "c:\Users\Zhalgas\Desktop\Pet project\TB\alerting-bot"
code .

# Create .env from template
Copy-Item .env.example .env
# Edit .env with your Telegram tokens
```

## Development Workflow

### Typical Day

1. **Check status**:
   ```bash
   docker compose ps
   docker compose logs --tail 20 bot
   ```

2. **Make changes** (edit locally):
   ```
   Edit config/config.yml for schedule/monitor changes
   Or edit bot/app/main.py for logic changes
   Or edit bot/requirements.txt for dependencies
   ```

3. **Rebuild and test**:
   ```bash
   docker compose up -d --build
   docker compose logs -f bot
   ```

4. **Verify in Telegram** (check your chat for message)

5. **Commit changes**:
   ```bash
   git add .
   git commit -m "description of changes"
   ```

## Common Development Tasks

### Task 1: Change Monitor Schedule

**Goal**: Run PostgreSQL checks every minute (instead of every 2 min)

```yaml
# config/config.yml
monitors:
  postgres:
    cron: "* * * * *"  # ← Every minute instead of "*/2"
```

**Rebuild**:
```bash
docker compose up -d
# No rebuild needed, config is mounted as volume
# Changes take effect on next scheduler cycle
```

### Task 2: Add a New PostgreSQL Metric

**Goal**: Monitor table count

```yaml
# config/config.yml → Add to postgres checks:
checks:
  - metric: "table_count"
    sql: "select count(*)::int from information_schema.tables where table_schema = 'observability'"
```

**Update code to render it**:
```python
# bot/app/main.py → In run_daily_report():
pg_stats = run_postgres_checks(cfg)
pg_body = "\n".join([
    f"{'db_connections':<22}: {pg_stats.get('db_connections')}",
    f"{'long_running_queries':<22}: {pg_stats.get('long_running_queries')}",
    f"{'table_count':<22}: {pg_stats.get('table_count')}",  # ← Add this
])
```

**Commit**:
```bash
git add config/config.yml bot/app/main.py
git commit -m "Add table count metric to postgres monitor"
docker compose up -d --build
docker compose logs -f bot
```

### Task 3: Add a New Python Dependency

**Goal**: Install `requests-retry` for better API resilience

```bash
# 1. Add to requirements.txt
echo "requests-retry==1.3.0" >> bot/requirements.txt

# 2. Rebuild container
docker compose up -d --build

# 3. Verify install
docker compose exec bot pip list | grep requests-retry
```

### Task 4: Debug Database Connection

**Goal**: Check what's in the observability database

```bash
# Open PostgreSQL shell
docker compose exec postgres psql -U obs -d observability

# Inside psql:
observability=# SELECT * FROM observability.metric_point LIMIT 5;
observability=# SELECT COUNT(*) FROM observability.alert_event;
observability=# \d observability.*     # List tables
observability=# \q                     # Exit
```

### Task 5: Implement Phase 1 - Airflow Monitor

**Step 1**: Create `bot/app/monitors/airflow.py`
```python
def run_airflow_checks(cfg: dict) -> dict:
    """
    Returns: {
        "total_dags": int,
        "failed_dagruns": int,
        "failed_dags": [{"dag_id": "...", "owner": "...", "error": "..."}]
    }
    """
    params = cfg["monitors"]["airflow"]["params"]
    base_url = params["base_url"]
    token = os.environ.get(params["token_env"])
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Query Airflow API
    response = requests.get(f"{base_url}/dags", headers=headers, timeout=20)
    response.raise_for_status()
    
    dags_data = response.json()
    total_dags = dags_data.get("total_entries", 0)
    
    # Get failed runs
    failed_runs = requests.get(
        f"{base_url}/dagRuns?state=failed&limit=15",
        headers=headers,
        timeout=20
    ).json()
    
    # Parse and return structured data
    return {
        "total_dags": total_dags,
        "failed_dagruns": len(failed_runs.get("dag_runs", [])),
        "failed_dags": [...]
    }
```

**Step 2**: Register in `config/config.yml` (already done, just ensure enabled=true)

**Step 3**: Add job in `bot/app/main.py`:
```python
# In main():
if cfg["monitors"]["airflow"]["enabled"]:
    airflow_cron = cfg["monitors"]["airflow"]["cron"]
    sched.add_job(run_airflow_checks, CronTrigger.from_crontab(airflow_cron))
```

**Step 4**: Update `run_daily_report()` to use real data:
```python
# Replace:
airflow_body = "\n".join([...])  # TBD

# With:
af_stats = run_airflow_checks(cfg)
airflow_body = "\n".join([
    f"{'Total DAGs':<22}: {af_stats.get('total_dags')}",
    f"{'Failed Runs (24h)':<22}: {af_stats.get('failed_dagruns')}",
    f"{'Failed DAGs':<22}: {len(af_stats.get('failed_dags', []))}",
    "",
    "Failed DAGs (Top):",
    *[f"  - {dag['dag_id']} (owner: {dag['owner']})" for dag in af_stats.get('failed_dags', [])]
])
```

**Step 5**: Test and commit:
```bash
docker compose up -d --build
docker compose logs -f bot
# Wait for first report to see Airflow data
git add .
git commit -m "Phase 1: Implement Airflow API monitoring"
```

## Code Quality

### Testing Locally (Optional)

If you have Python 3.12 installed locally:

```bash
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r bot/requirements.txt

# Test imports
python -c "import yaml, psycopg2, requests, apscheduler; print('All imports OK')"

# Run syntax check
python -m py_compile bot/app/main.py
```

### Code Style

No strict linting required for Phase 0/1, but follow:
- PEP 8 naming conventions
- Docstrings for public functions
- Type hints in function signatures (optional)

Example:
```python
def run_postgres_checks(cfg: dict) -> dict:
    """
    Run PostgreSQL health checks defined in config.
    
    Args:
        cfg: Config dict with monitors.postgres.params.checks
        
    Returns:
        Dict of {metric_name: value}
    """
    ...
```

## Deployment Checklist

Before committing to main:

- [ ] Code tested locally: `docker compose up -d --build`
- [ ] No secrets in code (only in .env)
- [ ] Config changes documented in commit message
- [ ] README.md updated if new features added
- [ ] No debug prints left in code
- [ ] Docker builds successfully: `docker compose build`
- [ ] Logs are clean (no warnings/errors)

## Debugging Tips

### Enable Extra Logging

Add to `bot/app/main.py`:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Then rebuild: `docker compose up -d --build`

### Test Database Connectivity

```bash
# Inside bot container
docker compose exec bot python -c "
import psycopg2
import os
conn = psycopg2.connect(os.environ['DATABASE_URL'])
print('Connected:', conn)
"
```

### Test Telegram API

```bash
# Test without Docker
$token = $env:TELEGRAM_BOT_TOKEN
$chat_id = $env:TELEGRAM_CHAT_ID

curl "https://api.telegram.org/bot$token/sendMessage" -Method POST -Body @{
    chat_id = $chat_id
    text = "Test message"
} -ContentType "application/json"
```

### Check Scheduler Jobs

Add temporary logging in `main()`:
```python
sched.add_job(run_daily_report, CronTrigger.from_crontab(daily["cron"]))
print("Scheduled jobs:", sched.get_jobs())  # ← Add this
sched.start()
```

## Git Workflow

### Standard Flow

```bash
# 1. Pull latest
git pull

# 2. Create branch (optional for solo development)
git checkout -b feature/airflow-monitor

# 3. Make changes
# ... edit files locally ...

# 4. Test
docker compose up -d --build

# 5. Commit
git add .
git commit -m "Add Airflow API monitoring"

# 6. Push (when ready for production)
git push origin feature/airflow-monitor

# 7. Merge (PR review, then)
git checkout main
git merge feature/airflow-monitor
```

### Useful Commands

```bash
# Show changes
git status
git diff config/config.yml  # Show what changed

# Undo changes
git checkout -- config/config.yml  # Revert single file

# View history
git log --oneline
git log --oneline --graph --all

# See what will be committed
git add -p   # Interactive staging
```

## Performance Profiling

### Check Memory Usage

```bash
# Real-time stats
docker compose stats

# Sample output:
# CONTAINER   CPU %   MEM USAGE / LIMIT
# postgres    0.5%    150MiB / 1GiB
# bot         0.1%    80MiB / 1GiB
```

### Check Slow Queries

```bash
# Connect to PostgreSQL
docker compose exec postgres psql -U obs -d observability

# List slow queries (sessions > 5 min)
SELECT query, query_start FROM pg_stat_activity 
WHERE state <> 'idle' AND NOW() - query_start > INTERVAL '5 minutes';
```

---

**Remember**: Always test locally before pushing to production! 🚀
