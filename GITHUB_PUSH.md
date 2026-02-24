# 🔐 Push to GitHub - Authentication Guide

## Problem
```
fatal: Authentication failed for 'https://github.com/Zhalgaskhan/alerting-bot.git/'
```

This happens because GitHub requires personal access tokens for HTTPS authentication (not passwords).

---

## ✅ Solution: Use Personal Access Token (PAT)

### Step 1: Create GitHub Personal Access Token

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Give it a name: `alerting-bot-push`
4. Select scopes:
   - ✅ `repo` (full control of private repositories)
5. Click **"Generate token"**
6. **COPY the token** (you'll only see it once!)

Example token format: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

---

### Step 2: Push Using the Token

Option A: **Interactive (Recommended)**
```powershell
cd "c:\Users\Zhalgas\Desktop\Pet project\TB\alerting-bot"
git push -u origin main
# When prompted for password, paste your GitHub token
```

Option B: **Use Credential Manager (Easiest)**
```powershell
# Git will store your token securely
cd "c:\Users\Zhalgas\Desktop\Pet project\TB\alerting-bot"
git push -u origin main
# First time: enter your GitHub token as password
# Next time: automatically uses stored token
```

Option C: **Use HTTPS URL with Token (Not recommended, less secure)**
```powershell
git remote set-url origin https://YOUR_TOKEN@github.com/Zhalgaskhan/alerting-bot.git
git push -u origin main
```

---

## 🔄 Step-by-Step Instructions

### 1. Create Token on GitHub
- Visit: https://github.com/settings/tokens/new
- Name: `alerting-bot-push`
- Scopes: Check `repo`
- Click "Generate token"
- **Copy the token** (save it somewhere safe temporarily)

### 2. Push to GitHub
```powershell
cd "c:\Users\Zhalgas\Desktop\Pet project\TB\alerting-bot"
git push -u origin main
```

### 3. When Prompted
```
Username: Zhalgaskhan
Password: [paste your GitHub token here]
```

### 4. Verify Success
```powershell
git remote -v
# Should show: origin  https://github.com/Zhalgaskhan/alerting-bot.git (fetch)

git log --oneline
# Should show your 8 commits
```

---

## 🛡️ Security Best Practices

✅ **DO**:
- Use personal access tokens (not passwords)
- Enable "GitHub CLI" or "Credential Manager" to store token securely
- Use token with minimal required scopes
- Regenerate tokens periodically

❌ **DON'T**:
- Never share your token
- Never commit token to git
- Never paste token in URLs (unless in private environment)

---

## 🔗 Useful Links

- GitHub Tokens: https://github.com/settings/tokens
- Token Documentation: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- Credential Storage: https://docs.github.com/en/get-started/getting-started-with-git/caching-your-github-credentials-in-git

---

## ✨ After Push Success

Once you successfully push, you can:

```powershell
# View your repo on GitHub
Start-Process "https://github.com/Zhalgaskhan/alerting-bot"

# Clone elsewhere
git clone https://github.com/Zhalgaskhan/alerting-bot.git

# See all commits
git log --oneline --graph
```

---

**Ready to push?** Follow the steps above and your project will be on GitHub! 🚀
