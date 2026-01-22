# 📋 Environment Variables Configuration Guide

## Backend Environment Variables (.env in `backend/` folder)

### 1. **Django Configuration**
```env
DJANGO_SECRET_KEY=your-secret-key-change-in-production
DJANGO_DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com
```
- `DJANGO_SECRET_KEY`: Secret key for Django security (change in production)
- `DJANGO_DEBUG`: Set to False in production
- `ALLOWED_HOSTS`: Comma-separated list of allowed domains

---

### 2. **Database Configuration** (PostgreSQL)
```env
DB_ENGINE=postgresql
DB_NAME=crm_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```
- For **development (SQLite)**: Remove these or set `DB_ENGINE=sqlite3`
- For **production (PostgreSQL)**: Configure with your database details

---

### 3. **CORS Configuration**
```env
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001,https://yourdomain.com
```
- Add all frontend URLs that need to access the API

---

### 4. **OpenAI API** (For AI Features)
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx
```
**Get it from:**
- Visit: https://platform.openai.com/api-keys
- Sign up or login to OpenAI
- Create new API key
- Copy and paste here
**Used for:**
- Lead scoring
- Deal risk assessment
- Email generation
- AI chat assistant

---

### 5. **RazorPay Configuration** (For Payments)
```env
RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxx
```
**Get it from:**
- Visit: https://dashboard.razorpay.com/app/keys
- Sign up/login to Razorpay
- Copy Key ID and Secret
**Used for:**
- Subscription payments
- Plan upgrades/downgrades

---

### 6. **Email Configuration** (SMTP)
```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@crm.com
```
**For Gmail:**
- Enable 2-Factor Authentication
- Create App Password: https://myaccount.google.com/apppasswords
- Use app password in `EMAIL_HOST_PASSWORD`

**For Other Email Providers:**
- Gmail: smtp.gmail.com:587
- Outlook: smtp-mail.outlook.com:587
- SendGrid: smtp.sendgrid.net:587

---

### 7. **Redis/Celery Configuration** (For Background Jobs)
```env
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```
**Default for development:** redis://localhost:6379/0
**For production:** Use managed Redis service (AWS ElastiCache, Azure Cache, etc.)

---

### 8. **Sentry Configuration** (Error Tracking - Optional)
```env
SENTRY_DSN=https://xxxxx@sentry.io/xxxxx
```
**Get it from:**
- Visit: https://sentry.io
- Create account
- Create project for Django
- Copy DSN
**Used for:**
- Tracking production errors
- Error reporting
- Performance monitoring

---

## Frontend Environment Variables (.env.local in `frontend/` folder)

### Basic Configuration
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=true
```
- `NEXT_PUBLIC_API_URL`: Backend API endpoint
- `NEXT_PUBLIC_APP_NAME`: Application name
- `NEXT_PUBLIC_DEBUG`: Set to false in production

---

## 📝 Complete `.env` File Template (Backend)

```env
# ============================================
# DJANGO CONFIGURATION
# ============================================
DJANGO_SECRET_KEY=your-secret-key-change-in-production
DJANGO_DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com

# ============================================
# DATABASE CONFIGURATION
# ============================================
# For Development (SQLite) - Leave these commented
# DB_ENGINE=sqlite3

# For Production (PostgreSQL)
DB_ENGINE=postgresql
DB_NAME=crm_db
DB_USER=postgres
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432

# ============================================
# CORS CONFIGURATION
# ============================================
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

# ============================================
# OPENAI API (AI Features)
# ============================================
# Get from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx

# ============================================
# RAZORPAY PAYMENT (Subscriptions)
# ============================================
# Get from: https://dashboard.razorpay.com/app/keys
RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxx

# ============================================
# CELERY / REDIS (Background Jobs)
# ============================================
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# ============================================
# EMAIL CONFIGURATION
# ============================================
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@crm.com

# ============================================
# SENTRY (Error Tracking - Optional)
# ============================================
SENTRY_DSN=https://xxxxx@sentry.io/xxxxx
```

---

## 📝 Complete `.env.local` File Template (Frontend)

```env
# ============================================
# FRONTEND CONFIGURATION
# ============================================
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=true
```

---

## 🔑 API Keys & Services Summary Table

| Service | Variable | Where to Get | Used For |
|---------|----------|--------------|----------|
| **Django** | `DJANGO_SECRET_KEY` | Generate random string | App security |
| **OpenAI** | `OPENAI_API_KEY` | https://platform.openai.com/api-keys | AI features (scoring, emails, chat) |
| **RazorPay** | `RAZORPAY_KEY_ID` `RAZORPAY_KEY_SECRET` | https://dashboard.razorpay.com/app/keys | Payment processing |
| **Email (Gmail)** | `EMAIL_HOST_PASSWORD` | Gmail App Passwords | Send emails |
| **Email (Other)** | SMTP credentials | Your email provider | Send emails |
| **Redis** | `CELERY_BROKER_URL` | Run locally or managed service | Background jobs |
| **Sentry** | `SENTRY_DSN` | https://sentry.io | Error tracking |
| **Database** | `DB_PASSWORD` | Your PostgreSQL instance | Data storage |

---

## ✅ Development Setup Checklist

### Minimum Required (Development)
- [x] `DJANGO_SECRET_KEY` - Generate: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
- [x] `DJANGO_DEBUG=True` - For development
- [x] Database (SQLite by default, no config needed)
- [x] `CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001`

### Optional for Development
- [ ] `OPENAI_API_KEY` - Only if using AI features
- [ ] `RAZORPAY_*` - Only if testing payments
- [ ] `EMAIL_*` - Only if testing email
- [ ] `CELERY_*` - Only if testing background jobs

### Required for Production
- [ ] `DJANGO_SECRET_KEY` - Strong secret key
- [ ] `DJANGO_DEBUG=False` - Security setting
- [ ] Database (PostgreSQL recommended)
- [ ] `OPENAI_API_KEY` - For AI features
- [ ] `RAZORPAY_*` - For payments
- [ ] `EMAIL_*` - For user emails
- [ ] `CELERY_*` - For background tasks
- [ ] `SENTRY_DSN` - For error tracking

---

## 🚀 Quick Start

### Step 1: Create `.env` file in `backend/` folder
```bash
cd backend
touch .env
```

### Step 2: Add minimum configuration
```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
```

### Step 3: Create `.env.local` in `frontend/` folder
```bash
cd ../frontend
touch .env.local
```

### Step 4: Add frontend configuration
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_APP_NAME=AI CRM
NEXT_PUBLIC_DEBUG=true
```

### Step 5: Start servers
```bash
# Terminal 1: Backend
cd backend
python manage.py runserver

# Terminal 2: Frontend
cd frontend
npm run dev
```

---

## 🔐 Security Notes

1. **Never commit `.env` files** - Add to `.gitignore`
2. **Use different keys for production** - Don't use development keys in production
3. **Rotate keys regularly** - Especially `OPENAI_API_KEY` and payment keys
4. **Use environment variables in CI/CD** - Don't hardcode secrets
5. **Keep `DJANGO_SECRET_KEY` secret** - Use strong random string
6. **Use strong database passwords** - For PostgreSQL

---

## 📱 Production Environment Variables

For production deployment, use managed services:
- **Database**: AWS RDS, Azure Database, DigitalOcean
- **Redis**: AWS ElastiCache, Azure Cache for Redis
- **Email**: SendGrid, AWS SES, Mailgun
- **Error Tracking**: Sentry, Rollbar
- **Storage**: AWS S3, Azure Blob Storage

Set these through your hosting provider's environment variable settings, not in `.env` files.
