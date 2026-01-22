# 📊 Environment Variables Complete Overview

## Summary Table

| Variable | Purpose | Service | Required? | Cost | Get From |
|----------|---------|---------|-----------|------|----------|
| `DJANGO_SECRET_KEY` | Django app security | Django | ✅ YES | Free | Generate locally |
| `DJANGO_DEBUG` | Debug mode | Django | ✅ YES | Free | Manual setting |
| `ALLOWED_HOSTS` | Allowed domains | Django | ✅ YES | Free | Manual setting |
| `CORS_ALLOWED_ORIGINS` | CORS whitelist | Django | ✅ YES | Free | Manual setting |
| `DB_ENGINE` | Database type | Database | ✅ YES | Free* | Manual setting |
| `DB_NAME` | Database name | PostgreSQL | ⭐ If using PostgreSQL | Paid* | Your DB host |
| `DB_USER` | Database user | PostgreSQL | ⭐ If using PostgreSQL | Paid* | Your DB host |
| `DB_PASSWORD` | Database password | PostgreSQL | ⭐ If using PostgreSQL | Paid* | Your DB host |
| `DB_HOST` | Database host | PostgreSQL | ⭐ If using PostgreSQL | Paid* | Your DB host |
| `DB_PORT` | Database port | PostgreSQL | ⭐ If using PostgreSQL | Paid* | Your DB host |
| `OPENAI_API_KEY` | AI features | OpenAI | ⭐ Optional | ~$10/month | https://platform.openai.com |
| `RAZORPAY_KEY_ID` | Payments | RazorPay | ⭐ Optional | 2.3% + ₹3 | https://dashboard.razorpay.com |
| `RAZORPAY_KEY_SECRET` | Payments | RazorPay | ⭐ Optional | 2.3% + ₹3 | https://dashboard.razorpay.com |
| `EMAIL_HOST` | Email provider | SMTP | ⭐ Optional | Free* | Your email provider |
| `EMAIL_HOST_USER` | Email username | SMTP | ⭐ Optional | Free* | Your email provider |
| `EMAIL_HOST_PASSWORD` | Email password | SMTP | ⭐ Optional | Free* | Your email provider |
| `DEFAULT_FROM_EMAIL` | Default sender | SMTP | ⭐ Optional | Free* | Manual setting |
| `CELERY_BROKER_URL` | Background jobs | Redis | ⭐ Optional | Free* | Local/AWS |
| `CELERY_RESULT_BACKEND` | Job results | Redis | ⭐ Optional | Free* | Local/AWS |
| `SENTRY_DSN` | Error tracking | Sentry | ⭐ Optional | Free* | https://sentry.io |
| `NEXT_PUBLIC_API_URL` | API endpoint | Frontend | ✅ YES | Free | Manual setting |
| `NEXT_PUBLIC_APP_NAME` | App name | Frontend | ✅ YES | Free | Manual setting |
| `NEXT_PUBLIC_DEBUG` | Frontend debug | Frontend | ✅ YES | Free | Manual setting |

**Legend:**
- ✅ YES = Required for app to work
- ⭐ Optional = Nice to have but not required
- * = Free tier available

---

## By Use Case

### 🚀 Local Development (Minimum Setup)
```env
# Backend
DJANGO_SECRET_KEY=your-key
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=true
```
⏱️ Time to setup: **2 minutes**
💰 Cost: **Free**

---

### 🏢 Small Business Production
```env
# Backend - Everything above PLUS:
DJANGO_DEBUG=False
DB_ENGINE=postgresql
DB_NAME=crm_db
DB_USER=postgres
DB_PASSWORD=strong-password
DB_HOST=your-rds-host.amazonaws.com
DB_PORT=5432

EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Frontend
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api
NEXT_PUBLIC_DEBUG=false
```
⏱️ Time to setup: **30 minutes**
💰 Cost: **~$30-50/month**
- PostgreSQL: $12-15
- Email: Free
- Basic needs covered

---

### 🌟 Full-Featured SaaS
```env
# Backend - Everything above PLUS:
OPENAI_API_KEY=sk-xxx...
RAZORPAY_KEY_ID=rzp_xxx...
RAZORPAY_KEY_SECRET=xxx...
CELERY_BROKER_URL=redis://xxx:6379/0
SENTRY_DSN=https://xxx@sentry.io/xxx
```
⏱️ Time to setup: **60 minutes**
💰 Cost: **~$100-200/month**
- All features enabled
- Production-ready
- Error tracking
- Background jobs
- AI features
- Payments
- Email at scale

---

## Step-by-Step Setup Guide

### Step 1: Create Backend .env File
```bash
cd backend
cp .env.example .env
```

Edit `.env`:
```env
# Minimum for local development
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
```

### Step 2: Create Frontend .env.local File
```bash
cd frontend
cp .env.local.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=true
```

### Step 3 (Optional): Add API Keys
When ready, add API keys:

**For AI Features:**
1. Go to https://platform.openai.com/api-keys
2. Create API key
3. Add to `backend/.env`: `OPENAI_API_KEY=sk-xxx`

**For Payments:**
1. Go to https://dashboard.razorpay.com/app/keys
2. Copy Key ID and Secret
3. Add to `backend/.env`:
   ```env
   RAZORPAY_KEY_ID=xxx
   RAZORPAY_KEY_SECRET=xxx
   ```

**For Email:**
1. Use Gmail App Password or SendGrid
2. Add to `backend/.env`:
   ```env
   EMAIL_HOST=smtp.gmail.com
   EMAIL_HOST_USER=your@gmail.com
   EMAIL_HOST_PASSWORD=xxxx-xxxx-xxxx-xxxx
   ```

### Step 4: Start the App
```bash
# Terminal 1
cd backend
python manage.py runserver

# Terminal 2
cd frontend
npm run dev
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'django'"
**Solution:** Activate virtual environment
```bash
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate  # Windows
```

### "OPENAI_API_KEY not provided"
**Solution:** Add to `.env`:
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx
```

### "Connection refused" (Database)
**Solution:** Check DB settings in `.env`:
- For development: Remove DB variables (uses SQLite)
- For production: Verify PostgreSQL is running

### "CORS policy: No 'Access-Control-Allow-Origin' header"
**Solution:** Update `CORS_ALLOWED_ORIGINS` in `.env`:
```env
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001,https://yourdomain.com
```

### "Email sending failed"
**Solution:** Verify email settings:
```bash
# Test with Django shell
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Subject', 'Message', 'from@email.com', ['to@email.com'])
```

---

## 🔐 Security Checklist

- [ ] Create strong `DJANGO_SECRET_KEY`
- [ ] Set `DJANGO_DEBUG=False` for production
- [ ] Never commit `.env` files
- [ ] Add `.env` to `.gitignore`
- [ ] Use strong database passwords
- [ ] Rotate API keys monthly
- [ ] Use HTTPS in production
- [ ] Enable 2FA on all service accounts

---

## 📞 Service Status Links

| Service | Status Page | Docs | Support |
|---------|------------|------|---------|
| OpenAI | https://status.openai.com | https://platform.openai.com/docs | help@openai.com |
| RazorPay | https://status.razorpay.com | https://razorpay.com/docs | support@razorpay.com |
| SendGrid | https://status.sendgrid.com | https://sendgrid.com/docs | support@sendgrid.com |
| Sentry | https://status.sentry.io | https://docs.sentry.io | support@sentry.io |
| AWS | https://status.aws.amazon.com | https://docs.aws.amazon.com | aws-support@amazon.com |

---

**Version:** 1.0.0
**Last Updated:** January 22, 2026
**Author:** AI CRM Development Team
