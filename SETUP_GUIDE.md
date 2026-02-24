# 🚀 SETUP GUIDE - Alerting Bot

## ✅ What's Been Created

Your alerting bot project is **fully scaffolded and git-initialized**. All 16 files are committed.

### Directory Structure
```
alerting-bot/
├── bot/app/main.py           ← Main bot (scheduler, reporters, DB setup)
├── bot/Dockerfile            ← Python 3.12 container
├── bot/requirements.txt       ← Dependencies
├── config/config.yml         ← Monitors, schedules, timezone
├── config/dags.yml           ← DAG list
├── docker-compose.yml        ← PostgreSQL + Bot services
├── .env.example              ← Template (commit this)
├── .gitignore                ← Excludes .env, __pycache__
└── README.md                 ← Full documentation
```

## 🔑 Next Steps (5 minutes)

### 1. Get Telegram Credentials
Open Telegram:
- Talk to @BotFather → create bot → copy **TELEGRAM_BOT_TOKEN**
- Add bot to a group or DM it, send any message
- Open in browser: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
- Find `"chat":{"id": ...}` → copy as **TELEGRAM_CHAT_ID**

### 2. Create Local `.env` File
```bash
cp .env.example .env
# Edit .env with your credentials:
#   TELEGRAM_BOT_TOKEN=123456:ABC...
#   TELEGRAM_CHAT_ID=-1001234567890
```

### 3. Start Services
```bash
docker compose up -d --build
docker compose logs -f bot
```

**Expected output**:
- PostgreSQL starts (healthcheck passes)
- Bot starts, creates tables
- **You receive a Telegram message immediately** (startup report)
- Daily report scheduled for 09:00

### 4. Verify
```bash
docker compose ps
# Should show: postgres (healthy), bot (running)
```

### 5. Stop (when done testing)
```bash
docker compose down
```

## 📋 Phase 0 Status

✅ **Proves**:
- Docker Compose orchestration works
- Telegram HTML formatting works
- YAML config loading works
- APScheduler with cron triggers works
- PostgreSQL connection + schema creation works

⏳ **Phase 1 Next** (Step A):
- Implement Airflow API checks
- Replace "TBD" in daily reports with real data
- Query failed dagruns, show owner + error messages

## 🎯 Quick Reference

| Task | Command |
|------|---------|
| View logs | `docker compose logs -f bot` |
| Stop services | `docker compose down` |
| Rebuild | `docker compose up -d --build` |
| DB shell | `docker compose exec postgres psql -U obs -d observability` |
| Edit config | Edit `config/config.yml` → restart: `docker compose up -d` |

## 📚 Documentation

- **Full guide**: Read `README.md`
- **Config reference**: See `config/config.yml` comments
- **Development rules**: Check `.github/copilot-instructions.md`

## ⚡ Key Rules

1. **Never edit files inside containers** → Edit locally → rebuild
2. **.env is secret** → Never commit, use `.env.example` template
3. **Configs are source of truth** → All behavior in `config/` YAML files
4. **Database auto-setup** → Schemas/tables created on startup

---

**Ready to test?** Run `docker compose up -d --build` and watch for your Telegram message! 📱
