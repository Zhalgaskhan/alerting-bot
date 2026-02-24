# 🔧 Troubleshooting Guide

## Common Issues

### 1. "Connection refused" to PostgreSQL
**Symptom**: Bot crashes with `psycopg2.OperationalError: could not connect to server`

**Fix**:
```bash
# Check if postgres is healthy
docker compose ps
# Status should be: postgres (healthy)

# If not healthy, check logs
docker compose logs postgres

# Rebuild and wait for healthcheck
docker compose down
docker compose up -d --build
sleep 15  # Wait for healthcheck
docker compose logs -f bot
```

### 2. No Telegram Message Received
**Symptoms**: 
- Bot logs show no errors
- But no message in Telegram chat

**Debug**:
```bash
# Check bot logs for errors
docker compose logs bot | grep -i "error\|exception"

# Verify credentials in .env
cat .env
# Should have real tokens, not "replace_me"

# Test Telegram API directly
# Replace YOUR_TOKEN and YOUR_CHAT_ID:
curl "https://api.telegram.org/botYOUR_TOKEN/sendMessage?chat_id=YOUR_CHAT_ID&text=Test"
```

**Common causes**:
- ❌ Token is "replace_me" (didn't edit .env)
- ❌ Chat ID is negative but missing the minus sign
- ❌ Token is expired (recreate with @BotFather)

### 3. "Config file not found"
**Symptom**: `FileNotFoundError: [Errno 2] No such file or directory: '/app/config/config.yml'`

**Fix**:
```bash
# Ensure config files exist locally
ls -la config/

# Check docker-compose.yml volumes section
cat docker-compose.yml | grep -A 2 "volumes:"

# Rebuild
docker compose up -d --build
```

### 4. "Invalid YAML" in config files
**Symptom**: `yaml.YAMLError: mapping values are not allowed here`

**Fix**:
```bash
# Validate YAML syntax
python -m yaml config/config.yml  # or use online validator

# Common issues:
# - Tabs instead of spaces (YAML requires spaces)
# - Missing colons after keys
# - Unquoted special characters
```

## Performance Checks

### Monitor Resource Usage
```bash
docker compose stats
# Should see: postgres ~100-200MB, bot ~50-100MB
```

### Check Scheduled Jobs
```bash
docker compose logs bot | grep "Added job"
# Should show job registrations at startup
```

### Verify Database
```bash
# Connect to postgres
docker compose exec postgres psql -U obs -d observability

# Inside psql shell:
SELECT * FROM observability.metric_point LIMIT 10;
SELECT * FROM observability.alert_event LIMIT 10;
\d observability.*
```

## Log Analysis

### View All Logs
```bash
docker compose logs --tail 100 bot
```

### Filter Errors Only
```bash
docker compose logs bot 2>&1 | grep -i "error\|exception\|traceback"
```

### Follow Live Logs
```bash
docker compose logs -f bot
# Press Ctrl+C to stop
```

## Reset & Start Fresh

```bash
# Full cleanup
docker compose down -v    # -v removes volumes (postgres data too!)
rm -f .env                # Remove local secrets

# Rebuild
cp .env.example .env
nano .env                 # Add credentials
docker compose up -d --build
docker compose logs -f bot
```

## Windows-Specific Issues

### PowerShell Line Endings
If you edit files in Windows and get `LF will be replaced by CRLF` warnings:
```bash
git config core.safecrlf false
```

### Docker Desktop Not Running
```bash
# On Windows, ensure Docker Desktop is running
# Check system tray icon
# Or start manually: Win+R → docker

# Then in PowerShell:
docker --version  # Should return version, not "not found"
```

### Port Already in Use
```bash
# If 5432 (PostgreSQL) is already in use:
# Option 1: Stop conflicting service
# Option 2: Change port in docker-compose.yml:
#   ports:
#     - "5433:5432"  # Map to 5433 instead
```

---

**Still stuck?** 
1. Check bot logs: `docker compose logs bot --tail 50`
2. Verify `.env` has real tokens (not "replace_me")
3. Ensure PostgreSQL is healthy: `docker compose ps`
4. Read README.md for config reference
