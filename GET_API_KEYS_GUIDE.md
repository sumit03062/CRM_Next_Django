# 🎯 How to Get API Keys - Step by Step

## 1. OPENAI_API_KEY (For AI Features)

### What It Does
- Lead scoring (0-100 automatically)
- Deal risk assessment
- Email generation
- AI chat assistant

### How to Get It

**Step 1:** Visit https://platform.openai.com/api-keys

**Step 2:** Click "Create new secret key"
```
✨ You'll see a modal with option to create API key
```

**Step 3:** Copy the key (starts with `sk-`)
```
⚠️ Only shown once! Copy immediately
```

**Step 4:** Add to `backend/.env`
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx
```

**Cost:** Pay-as-you-go
- Scoring: ~$0.001 per lead
- Email: ~$0.0001 per email
- Chat: ~$0.02 per message

---

## 2. RAZORPAY_KEY_ID & RAZORPAY_KEY_SECRET (For Payments)

### What It Does
- Subscription payments
- Plan upgrades/downgrades
- Refund handling
- Invoice generation

### How to Get It

**Step 1:** Sign up at https://razorpay.com

**Step 2:** Go to Settings → API Keys
```
Location: https://dashboard.razorpay.com/app/keys
```

**Step 3:** You'll see two keys:
- **Key ID:** Used in frontend
- **Secret:** Used in backend (keep secret!)

**Step 4:** Add to `backend/.env`
```env
RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxx
```

**Cost:** 
- 2.3% + ₹3 per transaction (India)
- Different rates by country

---

## 3. EMAIL_HOST_PASSWORD (For Sending Emails)

### What It Does
- User verification emails
- Password reset emails
- Activity notifications
- Subscription confirmations

### Option A: Gmail (Free)

**Step 1:** Enable 2-Factor Authentication
```
Go to: https://myaccount.google.com/security
Enable 2-Factor Authentication
```

**Step 2:** Create App Password
```
Go to: https://myaccount.google.com/apppasswords
Select: Mail + Windows Computer
Generate password
```

**Step 3:** You'll see 16-character password
```
Example: xxxx-xxxx-xxxx-xxxx
⚠️ Copy this immediately!
```

**Step 4:** Add to `backend/.env`
```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=xxxx-xxxx-xxxx-xxxx
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

**Limits:**
- 500 emails/day (free account)
- Good for small teams

### Option B: SendGrid (Recommended for Production)

**Step 1:** Sign up at https://sendgrid.com

**Step 2:** Verify Domain
```
Go to: Settings → Sender Authentication
Add your domain (e.g., yourdomain.com)
Add DNS records from SendGrid
Wait for verification (5-15 minutes)
```

**Step 3:** Create API Key
```
Go to: Settings → API Keys
Click "Create API Key"
Name it "Backend API Key"
Copy the key (starts with SG.)
```

**Step 4:** Add to `backend/.env`
```env
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxx
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

**Cost:**
- Free: 100 emails/day
- Paid: Starting $9.95/month

---

## 4. CELERY_BROKER_URL (For Background Jobs)

### What It Does
- Send emails in background
- Process data imports
- Generate reports
- Scheduled tasks

### Local Development Setup

**Step 1:** Install Redis
```bash
# Windows - Download from: https://github.com/microsoftarchive/redis/releases
# Or use Docker: docker run -p 6379:6379 redis

# Mac: brew install redis
# Linux: sudo apt-get install redis-server
```

**Step 2:** Start Redis
```bash
redis-server
# Or: redis-server.exe (Windows)
```

**Step 3:** Add to `backend/.env`
```env
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### Production Setup (AWS ElastiCache)

**Step 1:** Create ElastiCache cluster
```
AWS Console → ElastiCache → Create Cluster
Engine: Redis
Node type: cache.t3.micro (free tier)
```

**Step 2:** Get endpoint
```
Copy: redis-xxxxx.xxxxx.ng.0001.use1.cache.amazonaws.com:6379
```

**Step 3:** Add to `backend/.env`
```env
CELERY_BROKER_URL=redis://redis-xxxxx.xxxxx.ng.0001.use1.cache.amazonaws.com:6379/0
CELERY_RESULT_BACKEND=redis://redis-xxxxx.xxxxx.ng.0001.use1.cache.amazonaws.com:6379/0
```

---

## 5. Database Credentials

### Local Development (SQLite - Default)
```
No setup needed! 
File created automatically: backend/db.sqlite3
```

### Production (PostgreSQL)

**Step 1:** Create RDS Instance
```
AWS RDS → Create Database
Engine: PostgreSQL 14+
DB Instance Class: db.t3.micro (free tier eligible)
```

**Step 2:** Get Connection Details
```
Endpoint: mydb.xxxxx.us-east-1.rds.amazonaws.com
Port: 5432 (default)
```

**Step 3:** Create Database & User
```sql
-- Connect to RDS
psql -h endpoint -U admin

-- Create database
CREATE DATABASE crm_db;

-- Create user
CREATE USER crm_user WITH PASSWORD 'strong-password';
ALTER ROLE crm_user SET client_encoding TO 'utf8';
ALTER ROLE crm_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE crm_user SET default_transaction_deferrable TO on;
GRANT ALL PRIVILEGES ON DATABASE crm_db TO crm_user;
```

**Step 4:** Add to `backend/.env`
```env
DB_ENGINE=postgresql
DB_NAME=crm_db
DB_USER=crm_user
DB_PASSWORD=strong-password
DB_HOST=mydb.xxxxx.us-east-1.rds.amazonaws.com
DB_PORT=5432
```

---

## 6. SENTRY_DSN (Error Tracking)

### What It Does
- Track production errors automatically
- Performance monitoring
- Session replay
- Error alerts

### How to Get It

**Step 1:** Sign up at https://sentry.io

**Step 2:** Create Project
```
New Project → Select "Django" → Create Project
```

**Step 3:** Copy DSN
```
You'll see: https://xxxx@sentry.io/1234567
This is your SENTRY_DSN
```

**Step 4:** Add to `backend/.env`
```env
SENTRY_DSN=https://xxxx@sentry.io/1234567
```

**Cost:**
- Free: 10K events/month
- Paid: Starting $29/month

---

## 7. DJANGO_SECRET_KEY

### How to Generate

**Method 1: Django Command**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Method 2: Python**
```bash
python -c "import secrets; print(''.join(secrets.choice('abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)') for i in range(50)))"
```

**Result:**
```
django-insecure-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Step 4:** Add to `backend/.env`
```env
DJANGO_SECRET_KEY=django-insecure-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**⚠️ IMPORTANT:**
- Keep this SECRET
- Never commit to git
- Change in production
- Rotate monthly

---

## Complete .env File Example

### Backend (`backend/.env`)
```env
# Django
DJANGO_SECRET_KEY=django-insecure-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DJANGO_DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_ENGINE=postgresql
DB_NAME=crm_db
DB_USER=crm_user
DB_PASSWORD=your-strong-password
DB_HOST=mydb.xxxxx.us-east-1.rds.amazonaws.com
DB_PORT=5432

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# OpenAI
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx

# RazorPay
RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxx

# Email
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxx
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# Redis
CELERY_BROKER_URL=redis://redis-xxxxx.xxxxx.ng.0001.use1.cache.amazonaws.com:6379/0
CELERY_RESULT_BACKEND=redis://redis-xxxxx.xxxxx.ng.0001.use1.cache.amazonaws.com:6379/0

# Sentry
SENTRY_DSN=https://xxxxx@sentry.io/1234567
```

### Frontend (`frontend/.env.local`)
```env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=false
```

---

## Testing Your Configuration

### Test Backend Connection
```bash
cd backend
python manage.py shell
>>> from django.conf import settings
>>> print(settings.SECRET_KEY[:10])  # Should show first 10 chars
>>> print(settings.DEBUG)  # Should show your DEBUG value
>>> exit()
```

### Test Email
```bash
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail(
    'Test Email',
    'This is a test',
    'from@email.com',
    ['to@email.com'],
)
>>> exit()
```

### Test OpenAI
```bash
python manage.py shell
>>> import openai
>>> openai.api_key = "your-api-key"
>>> response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}]
)
>>> print(response.choices[0].message.content)
>>> exit()
```

---

## Quick Reference Commands

```bash
# Generate Django secret key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Start Redis
redis-server

# Start Django with custom settings
DJANGO_SETTINGS_MODULE=core.settings python manage.py runserver

# Test email configuration
python manage.py shell < send_test_email.py

# Check all environment variables
env | grep -i "django\|openai\|razorpay\|email"
```

---

**Last Updated:** January 22, 2026
**Next Review:** July 2026
