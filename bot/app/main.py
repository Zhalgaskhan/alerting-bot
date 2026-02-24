import os
import yaml
import time
import requests
import psycopg2
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timezone

def load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def tg_send(token: str, chat_id: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    r = requests.post(url, json={
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }, timeout=20)
    r.raise_for_status()

def render_report(sections: list[tuple[str, str]]) -> str:
    # Telegram HTML: <b>, <code>, <pre>
    lines = []
    lines.append(f"<b>📊 Ежедневный отчёт SLA серверов и систем</b>")
    lines.append(f"Дата: {datetime.now().strftime('%Y-%m-%d')}")
    lines.append("")
    for title, body in sections:
        lines.append("━━━━━━━━━━━━━━━━━━━━━━")
        lines.append(f"<b>{title}</b>")
        lines.append("━━━━━━━━━━━━━━━━━━━━━━")
        lines.append(f"<pre>{body}</pre>")
        lines.append("")
    return "\n".join(lines)

def pg_connect():
    dsn = os.environ["DATABASE_URL"]
    return psycopg2.connect(dsn)

def ensure_tables():
    ddl = """
    CREATE SCHEMA IF NOT EXISTS observability;

    CREATE TABLE IF NOT EXISTS observability.metric_point (
      ts            TIMESTAMPTZ NOT NULL,
      monitor_name  TEXT NOT NULL,
      metric_name   TEXT NOT NULL,
      value_num     DOUBLE PRECISION,
      value_text    TEXT,
      labels        JSONB NOT NULL DEFAULT '{}'::jsonb
    );

    CREATE TABLE IF NOT EXISTS observability.alert_event (
      id            BIGSERIAL PRIMARY KEY,
      ts            TIMESTAMPTZ NOT NULL DEFAULT now(),
      alert_key     TEXT NOT NULL,
      monitor_name  TEXT NOT NULL,
      severity      TEXT NOT NULL,
      title         TEXT NOT NULL,
      message       TEXT NOT NULL
    );
    """
    with pg_connect() as conn:
        with conn.cursor() as cur:
            cur.execute(ddl)
        conn.commit()

def run_postgres_checks(cfg: dict) -> dict:
    checks = cfg["monitors"]["postgres"]["params"]["checks"]
    results = {}
    with pg_connect() as conn:
        with conn.cursor() as cur:
            for chk in checks:
                cur.execute(chk["sql"])
                val = cur.fetchone()[0]
                results[chk["metric"]] = val
    return results

def run_daily_report():
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    config_path = os.environ["CONFIG_PATH"]
    dags_path = os.environ["DAGS_PATH"]

    cfg = load_yaml(config_path)
    dags_cfg = load_yaml(dags_path)

    # Example: Postgres stats
    pg_stats = run_postgres_checks(cfg)
    pg_body = "\n".join([
        f"{'db_connections':<22}: {pg_stats.get('db_connections')}",
        f"{'long_running_queries':<22}: {pg_stats.get('long_running_queries')}",
    ])

    # Example: Airflow summary placeholder (you will replace with real API calls)
    total_dags = len(dags_cfg.get("dags", []))
    airflow_body = "\n".join([
        f"{'Total DAGs':<22}: {total_dags}",
        f"{'Successful Runs':<22}: TBD",
        f"{'Failed DAGs':<22}: TBD",
        f"{'SLA Success':<22}: TBD",
        "",
        "Failed DAGs (Top):",
        "TBD"
    ])

    msg = render_report([
        ("🛠 SYSTEM STATUS", "Airflow: TBD\nKafka: TBD\nDWH: TBD"),
        ("🗄 POSTGRES", pg_body),
        ("📦 AIRFLOW SUMMARY", airflow_body),
    ])

    tg_send(token, chat_id, msg)

def main():
    ensure_tables()

    cfg = load_yaml(os.environ["CONFIG_PATH"])
    tz = cfg.get("timezone", "Asia/Almaty")

    sched = BlockingScheduler(timezone=tz)

    # Daily report schedule
    daily = cfg["reports"]["daily_sla"]
    if daily.get("enabled", True):
        sched.add_job(run_daily_report, CronTrigger.from_crontab(daily["cron"]))

    # Also run once at startup (handy while testing)
    run_daily_report()

    sched.start()

if __name__ == "__main__":
    main()
