# 🔑 API Keys & Environment Variables - Quick Reference

## 1️⃣ **OpenAI API** (For AI Features)
**Status:** ⭐ RECOMMENDED for full features

| Detail | Value |
|--------|-------|
| **Env Variable** | `OPENAI_API_KEY` |
| **Get from** | https://platform.openai.com/api-keys |
| **Key Format** | Starts with `sk-` |
| **Cost** | Pay-as-you-go (~$0.01 per 1K tokens) |
| **Setup Time** | 5 minutes |
| **Used For** | Lead scoring, deal risk, email generation, AI chat |

**Steps:**
1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (starts with `sk-`)
4. Add to `.env`: `OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx`

---

## 2️⃣ **RazorPay Payment Gateway** (For Subscriptions)
**Status:** ⭐ RECOMMENDED for SaaS features

| Detail | Value |
|--------|-------|
| **Env Variables** | `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` |
| **Get from** | https://dashboard.razorpay.com/app/keys |
| **Cost** | 2.3% + ₹3 per transaction (India) |
| **Setup Time** | 10 minutes |
| **Used For** | Subscription payments, plan upgrades |

**Steps:**
1. Sign up at https://razorpay.com
2. Go to https://dashboard.razorpay.com/app/keys
3. Copy both Key ID and Secret
4. Add to `.env`:
   ```env
   RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxxx
   RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxx
   ```

---

## 3️⃣ **Email Service** (For Notifications)
**Status:** ⭐ RECOMMENDED

### Option A: Gmail (Free)
| Detail | Value |
|--------|-------|
| **Env Variables** | `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` |
| **Setup Time** | 15 minutes |
| **Cost** | Free |
| **Limits** | 500 emails/day |

**Steps:**
1. Enable 2-Factor Authentication on Gmail
2. Create App Password: https://myaccount.google.com/apppasswords
3. Add to `.env`:
   ```env
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=xxxx-xxxx-xxxx-xxxx
   DEFAULT_FROM_EMAIL=noreply@crm.com
   ```

### Option B: SendGrid (Recommended for Production)
| Detail | Value |
|--------|-------|
| **Cost** | Free tier: 100 emails/day |
| **Website** | https://sendgrid.com |
| **Setup Time** | 10 minutes |

**Steps:**
1. Sign up at https://sendgrid.com
2. Create API key in Settings > API Keys
3. Add to `.env`:
   ```env
   EMAIL_HOST=smtp.sendgrid.net
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=apikey
   EMAIL_HOST_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxx
   DEFAULT_FROM_EMAIL=noreply@crm.com
   ```

---

## 4️⃣ **Redis/Celery** (For Background Jobs)
**Status:** ⭐ OPTIONAL (for development)

| Detail | Value |
|--------|-------|
| **Env Variables** | `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` |
| **Default Value** | `redis://localhost:6379/0` |
| **Used For** | Background tasks, email queue, scheduled jobs |

**Local Development:**
- Run: `redis-server` (start Redis locally)
- Add to `.env`: `CELERY_BROKER_URL=redis://localhost:6379/0`

**Production:**
- Use AWS ElastiCache or Azure Cache for Redis
- Add URL from your provider

---

## 5️⃣ **Database** (For Data Storage)
**Status:** ⭐ REQUIRED

### Option A: SQLite (Development - Default)
| Detail | Value |
|--------|-------|
| **Setup** | None - works out of the box |
| **File** | `db.sqlite3` |
| **Good for** | Local development |

No `.env` configuration needed!

### Option B: PostgreSQL (Production)
| Detail | Value |
|--------|-------|
| **Env Variables** | `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` |
| **Cost** | ~$12-30/month (AWS RDS, Heroku) |
| **Setup Time** | 15 minutes |

**Add to `.env`:**
```env
DB_ENGINE=postgresql
DB_NAME=crm_db
DB_USER=postgres
DB_PASSWORD=your-strong-password
DB_HOST=your-database-host.rds.amazonaws.com
DB_PORT=5432
```

---

## 6️⃣ **Sentry** (Error Tracking)
**Status:** ⭐ OPTIONAL for production

| Detail | Value |
|--------|-------|
| **Env Variable** | `SENTRY_DSN` |
| **Get from** | https://sentry.io |
| **Cost** | Free tier: 10K events/month |
| **Setup Time** | 5 minutes |
| **Used For** | Track production errors |

**Steps:**
1. Sign up at https://sentry.io
2. Create project for Django
3. Copy DSN
4. Add to `.env`: `SENTRY_DSN=https://xxxxx@sentry.io/xxxxx`

---

## 7️⃣ **Django Security Keys**
**Status:** ⭐ REQUIRED

| Detail | Value |
|--------|-------|
| **Env Variable** | `DJANGO_SECRET_KEY` |
| **Used For** | Django security (sessions, CSRF tokens) |
| **Security** | ⚠️ KEEP SECRET - Never commit to git |

**Generate new key:**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Add to `.env`:**
```env
DJANGO_SECRET_KEY=django-insecure-12345abcde...
```

---

## 📋 Minimum Setup for Development

```env
# Backend (.env)
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
```

```env
# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=true
```

✅ **This is enough to run the app locally!**

---

## 📋 Full Setup for Production

```env
# Backend (.env)
DJANGO_SECRET_KEY=your-production-secret-key
DJANGO_DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

DB_ENGINE=postgresql
DB_NAME=crm_db
DB_USER=postgres
DB_PASSWORD=strong-password
DB_HOST=your-rds-host
DB_PORT=5432

OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx
RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxx
EMAIL_HOST=smtp.sendgrid.net
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxx
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
CELERY_BROKER_URL=redis://your-redis-host:6379/0
SENTRY_DSN=https://xxxxx@sentry.io/xxxxx
```

```env
# Frontend (.env.local)
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=false
```

---

## 🚨 Important Reminders

1. **Never commit `.env` files** - Add to `.gitignore`
   ```bash
   echo ".env" >> .gitignore
   echo ".env.local" >> .gitignore
   ```

2. **Use `.env.example` for templates** - Show developers what vars are needed
   ```bash
   cp .env.example .env
   cp frontend/.env.local.example frontend/.env.local
   ```

3. **Rotate keys in production** - Update monthly
4. **Use strong passwords** - Min 16 characters with special chars
5. **Keep secrets secret** - Never share with anyone

---

## 🔗 Useful Links

- [OpenAI API Keys](https://platform.openai.com/api-keys)
- [RazorPay Dashboard](https://dashboard.razorpay.com/app/keys)
- [Gmail App Passwords](https://myaccount.google.com/apppasswords)
- [SendGrid API Keys](https://app.sendgrid.com/settings/api_keys)
- [Sentry Project Setup](https://sentry.io)
- [AWS RDS Console](https://aws.amazon.com/rds/)
- [AWS ElastiCache](https://aws.amazon.com/elasticache/)

---

**Last Updated:** January 22, 2026
