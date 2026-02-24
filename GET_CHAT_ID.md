# How to Get Your TELEGRAM_CHAT_ID

## Step 1: Get Your Bot's Chat ID

### Option A: Send message to your bot directly (RECOMMENDED)

1. Open Telegram and search for: `@mc_telegram_alerting_bot`
2. Click on it → **Send** → Type any message (e.g., "hello")
3. Open this URL in your browser:
   ```
   https://api.telegram.org/bot8706908166:AAHmWAOisoBlyqDx-IdYr2bhPlU7twGmais/getUpdates
   ```
4. Look for this in the response:
   ```json
   {
     "ok": true,
     "result": [
       {
         "update_id": 123456789,
         "message": {
           "message_id": 1,
           "date": ...,
           "chat": {
             "id": YOUR_CHAT_ID_HERE,  ← This is your TELEGRAM_CHAT_ID
             "first_name": "Your Name",
             "type": "private"
           },
           "text": "hello"
         }
       }
     ]
   }
   ```
5. Copy the `"id"` value from the `"chat"` object (probably starts with your user ID)

### Option B: Add bot to a Group (for group notifications)

1. Create a new group in Telegram
2. Add `@mc_telegram_alerting_bot` to the group
3. Send a message like "test"
4. Open: `https://api.telegram.org/bot8706908166:AAHmWAOisoBlyqDx-IdYr2bhPlU7twGmais/getUpdates`
5. Look for negative `"id"` in the response (group chats have negative IDs like -1001234567890)

## Step 2: Update .env File

Once you have your chat ID:

```bash
# Edit .env file and replace "replace_me" with your actual chat ID:
TELEGRAM_CHAT_ID=YOUR_ACTUAL_CHAT_ID_HERE
```

## Example
If your chat ID from the API response is `123456789`, your `.env` should be:

```
TELEGRAM_BOT_TOKEN=8706908166:AAHmWAOisoBlyqDx-IdYr2bhPlU7twGmais
TELEGRAM_CHAT_ID=123456789
AIRFLOW_API_TOKEN=replace_me
```

---

**Once you've updated .env, you can start the bot!**

```powershell
cd "c:\Users\Zhalgas\Desktop\Pet project\TB\alerting-bot"
docker compose up -d --build
docker compose logs -f bot
```

You should see the bot start, create database tables, and send you a test message on Telegram within seconds!
