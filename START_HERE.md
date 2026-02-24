# 🚀 Next Steps - Bot Setup & Testing

## ✅ What's Done

Your bot credentials from BotFather are stored:
- ✅ Bot created: `@mc_telegram_alerting_bot`
- ✅ Token: `8706908166:AAHmWAOisoBlyqDx-IdYr2bhPlU7twGmais`
- ✅ Token saved to `.env` file (secure, not committed)

## ⏳ What's Next (5 Minutes)

### Step 1: Get Your Chat ID
Follow the guide in `GET_CHAT_ID.md`:

1. Open Telegram → Search `@mc_telegram_alerting_bot`
2. Send a message (e.g., "test")
3. Open in browser:
   ```
   https://api.telegram.org/bot8706908166:AAHmWAOisoBlyqDx-IdYr2bhPlU7twGmais/getUpdates
   ```
4. Find your `chat_id` in the response (look for `"chat": {"id": YOUR_ID}`)
5. Copy the ID number

### Step 2: Update .env

Edit `.env` file in VS Code:

```
TELEGRAM_BOT_TOKEN=8706908166:AAHmWAOisoBlyqDx-IdYr2bhPlU7twGmais
TELEGRAM_CHAT_ID=YOUR_ACTUAL_CHAT_ID_HERE
AIRFLOW_API_TOKEN=replace_me
```

Replace `YOUR_ACTUAL_CHAT_ID_HERE` with the number from Step 1 (e.g., `123456789`)

### Step 3: Start Docker Services

```powershell
cd "c:\Users\Zhalgas\Desktop\Pet project\TB\alerting-bot"
docker compose up -d --build
```

Watch the logs:
```powershell
docker compose logs -f bot
```

### Step 4: Check Telegram 📱

Within 5 seconds, you should receive a message in Telegram from your bot with:
- 📊 Daily SLA report
- 🛠 System status
- 🗄 PostgreSQL metrics (connections, long-running queries)
- 📦 Airflow summary (TBD for now)

## 🎯 What to Expect

```
Expected log output:
  postgres (healthy) ✓
  bot creating tables... ✓
  Loading config from /app/config/config.yml ✓
  Scheduler started with timezone Asia/Almaty ✓
  Sending daily report... ✓
  
Expected Telegram message:
  📊 Ежедневный отчёт SLA серверов и систем
  Дата: 2026-02-24
  
  ━━━━━━━━━━━━━━━━━━━━━━
  🛠 SYSTEM STATUS
  ━━━━━━━━━━━━━━━━━━━━━━
  Airflow: TBD
  Kafka: TBD
  DWH: TBD
  
  ━━━━━━━━━━━━━━━━━━━━━━
  🗄 POSTGRES
  ━━━━━━━━━━━━━━━━━━━━━━
  db_connections         : X
  long_running_queries   : 0
```

## 🔧 Troubleshooting

**No Telegram message received?**

1. Check bot logs:
   ```powershell
   docker compose logs bot | grep -i "error\|exception"
   ```

2. Verify `.env` has real values (not "replace_me")
   ```powershell
   Get-Content .env
   ```

3. Verify PostgreSQL is healthy:
   ```powershell
   docker compose ps
   # postgres status should be "healthy"
   ```

4. Test Telegram API directly:
   ```powershell
   $token = "8706908166:AAHmWAOisoBlyqDx-IdYr2bhPlU7twGmais"
   $chatId = "YOUR_CHAT_ID"
   Invoke-WebRequest -Uri "https://api.telegram.org/bot$token/sendMessage?chat_id=$chatId&text=Test"
   ```

**PostgreSQL healthcheck failing?**
```powershell
docker compose logs postgres | tail -20
docker compose down -v
docker compose up -d --build
sleep 15  # Wait for healthcheck
```

**Docker not starting?**
```powershell
# Ensure Docker Desktop is running
# Try rebuild
docker compose down
docker compose up -d --build --verbose
```

## 📋 Summary

| Task | Command | Expected Result |
|------|---------|-----------------|
| Get chat_id | Open getUpdates URL | See your `chat_id` in JSON |
| Update .env | Edit `.env` file | TELEGRAM_CHAT_ID with real ID |
| Start bot | `docker compose up -d --build` | postgres and bot running |
| View logs | `docker compose logs -f bot` | "Scheduler started", no errors |
| Verify | Check Telegram | Receive test message |

## ✨ Success Checklist

- [ ] Telegram bot created with BotFather
- [ ] Token in `.env` file
- [ ] Chat ID obtained and in `.env`
- [ ] `docker compose up -d --build` runs successfully
- [ ] PostgreSQL shows healthy status
- [ ] Bot starts and creates tables
- [ ] Telegram message received with daily report
- [ ] No errors in logs

---

**Ready?** Start with Step 1 in the "What's Next" section above! 🚀

**Questions?** Check `GET_CHAT_ID.md` or `TROUBLESHOOTING.md`
