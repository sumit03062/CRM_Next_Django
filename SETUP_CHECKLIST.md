# ✅ Environment Setup Checklist

## Local Development Setup (5 minutes)

### Required (Copy from defaults)
- [ ] Copy `backend/.env.example` → `backend/.env`
- [ ] Copy `frontend/.env.local.example` → `frontend/.env.local`
- [ ] Generate `DJANGO_SECRET_KEY` and add to backend/.env
- [ ] Keep database as SQLite (default)
- [ ] CORS_ALLOWED_ORIGINS stays as `http://localhost:3000,http://localhost:3001`

### Test It Works
- [ ] Start backend: `python manage.py runserver` (port 8000)
- [ ] Start frontend: `npm run dev` (port 3001)
- [ ] Visit http://localhost:3001 in browser
- [ ] Click "Sign in with credentials"
- [ ] Login should work

---

## Small Business Setup (30 minutes)

### Add to Required Setup Above
- [ ] Get OpenAI API key: https://platform.openai.com/api-keys
  - [ ] Add `OPENAI_API_KEY` to `backend/.env`

- [ ] Setup Email (Gmail)
  - [ ] Enable 2FA on Gmail account
  - [ ] Create app password: https://myaccount.google.com/apppasswords
  - [ ] Add `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` to `backend/.env`

- [ ] Optional: RazorPay for payments
  - [ ] Sign up: https://razorpay.com
  - [ ] Get Key ID and Secret from dashboard
  - [ ] Add `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` to `backend/.env`

### Test It Works
- [ ] AI lead scoring works
- [ ] Email sending works
- [ ] Payments work (if using RazorPay)

---

## Production Setup (1-2 hours)

### Database Migration
- [ ] Create PostgreSQL on AWS RDS or similar
- [ ] Create database and user
- [ ] Update `backend/.env`:
  - [ ] `DB_ENGINE=postgresql`
  - [ ] `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`

### Background Jobs
- [ ] Create Redis cluster (AWS ElastiCache)
- [ ] Update `backend/.env`:
  - [ ] `CELERY_BROKER_URL`
  - [ ] `CELERY_RESULT_BACKEND`

### Email Service
- [ ] Setup SendGrid (recommended)
- [ ] Get API key
- [ ] Verify domain
- [ ] Update `backend/.env` with SendGrid credentials

### Error Tracking
- [ ] Sign up to Sentry: https://sentry.io
- [ ] Create Django project
- [ ] Get DSN
- [ ] Add `SENTRY_DSN` to `backend/.env`

### Frontend
- [ ] Update `frontend/.env.local`:
  - [ ] `NEXT_PUBLIC_API_URL` to your production domain
  - [ ] `NEXT_PUBLIC_DEBUG=false`

### Security
- [ ] Generate new `DJANGO_SECRET_KEY`
- [ ] Change `DJANGO_DEBUG=False`
- [ ] Set `ALLOWED_HOSTS` properly
- [ ] Use HTTPS URLs only
- [ ] Review security checklist (in ENVIRONMENT_SETUP_COMPLETE.md)

### Deploy
- [ ] Run migrations: `python manage.py migrate`
- [ ] Create superuser: `python manage.py createsuperuser`
- [ ] Collect static: `python manage.py collectstatic --noinput`
- [ ] Start services (Django, Celery, Redis)
- [ ] Test all features

---

## Environment Variable Map

| Variable | Where | What For | How to Get |
|----------|-------|----------|-----------|
| **DJANGO_SECRET_KEY** | backend/.env | Django security key | Generate with python command |
| **DJANGO_DEBUG** | backend/.env | Debug mode (False in prod) | Set to True/False |
| **ALLOWED_HOSTS** | backend/.env | Allowed domains | Your domain name |
| **DB_ENGINE** | backend/.env | Database type | sqlite3 or postgresql |
| **DB_NAME** | backend/.env | Database name | Create in RDS or SQLite |
| **DB_USER** | backend/.env | Database user | Create in RDS |
| **DB_PASSWORD** | backend/.env | Database password | Create in RDS |
| **DB_HOST** | backend/.env | Database host | RDS endpoint or localhost |
| **DB_PORT** | backend/.env | Database port | 5432 for postgres, 0 for sqlite |
| **CORS_ALLOWED_ORIGINS** | backend/.env | Frontend URLs | http://localhost:3001 or yourdomain.com |
| **OPENAI_API_KEY** | backend/.env | AI features | platform.openai.com/api-keys |
| **RAZORPAY_KEY_ID** | backend/.env | Payments - Public | dashboard.razorpay.com/app/keys |
| **RAZORPAY_KEY_SECRET** | backend/.env | Payments - Private | dashboard.razorpay.com/app/keys |
| **EMAIL_HOST** | backend/.env | Email server | smtp.gmail.com or smtp.sendgrid.net |
| **EMAIL_HOST_USER** | backend/.env | Email username | your-email@gmail.com or apikey |
| **EMAIL_HOST_PASSWORD** | backend/.env | Email password | App password or API key |
| **EMAIL_PORT** | backend/.env | Email port | 587 |
| **EMAIL_USE_TLS** | backend/.env | Email encryption | True |
| **DEFAULT_FROM_EMAIL** | backend/.env | From address | noreply@yourdomain.com |
| **CELERY_BROKER_URL** | backend/.env | Background jobs broker | redis://localhost:6379/0 |
| **CELERY_RESULT_BACKEND** | backend/.env | Jobs results storage | redis://localhost:6379/0 |
| **SENTRY_DSN** | backend/.env | Error tracking | sentry.io project DSN |
| **NEXT_PUBLIC_API_URL** | frontend/.env.local | Backend API URL | http://localhost:8000/api |
| **NEXT_PUBLIC_APP_NAME** | frontend/.env.local | App title | AI CRM |
| **NEXT_PUBLIC_DEBUG** | frontend/.env.local | Debug mode | true/false |

---

## Cost Estimate by Setup Level

### Local Development
```
Total Cost: $0/month
Setup Time: 5 minutes

Included:
✓ Django backend
✓ Next.js frontend
✓ SQLite database
✓ 1 user
✓ Limited AI (optional key)
```

### Small Business (10 users, 100 leads/month)
```
Total Cost: $20-50/month
Setup Time: 30 minutes

Costs:
+ Gmail (free) - 0
+ OpenAI $0.10/day - $3
+ RazorPay (1000 transactions) - $25
+ Sentry free - $0
= ~$28/month
```

### Growing SaaS (100 users, 10,000 leads/month)
```
Total Cost: $150-300/month
Setup Time: 2 hours

Costs:
+ SendGrid pro - $30
+ RDS PostgreSQL db.t3.small - $30
+ Redis ElastiCache cache.t3.micro - $15
+ OpenAI GPT-4 usage - $50
+ Sentry pro - $50
+ EC2 for backend - $25
= ~$200/month
```

### Enterprise (1000+ users, 100k+ leads/month)
```
Total Cost: $1000+/month
Setup Time: Full DevOps day

Requires:
+ Load balancing
+ Auto-scaling
+ CDN for frontend
+ Database replication
+ Advanced monitoring
+ Dedicated support
```

---

## Common Issues & Solutions

### "ModuleNotFoundError: No module named 'django'"
**Solution:** Activate virtual environment
```bash
# Windows
.venv\Scripts\activate

# Mac/Linux
source .venv/bin/activate
```

### "Connection refused at localhost:8000"
**Solution:** Start backend server
```bash
cd backend
python manage.py runserver
```

### "API returns 404"
**Solution:** Check URL in frontend .env.local
```env
# Should be
NEXT_PUBLIC_API_URL=http://localhost:8000/api

# Not
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### "Email not sending"
**Solution:** Check credentials in backend/.env
```bash
# Test email
python manage.py shell
from django.core.mail import send_mail
send_mail('Test', 'Body', 'from@example.com', ['to@example.com'])
```

### "CORS error in browser console"
**Solution:** Add frontend URL to CORS_ALLOWED_ORIGINS
```env
CORS_ALLOWED_ORIGINS=http://localhost:3001
```

### "OpenAI API rate limit"
**Solution:** Add billing method to OpenAI account
```
https://platform.openai.com/account/billing/overview
```

---

## Next Steps

1. **Copy .env files** from .example templates
2. **Generate Django secret key** and add it
3. **Keep everything else as default** for now
4. **Start both servers**
5. **Test login** at http://localhost:3001
6. **Add API keys later** as you need features

Once basic setup works, add API keys one at a time:
- First: **OpenAI** (for AI features)
- Then: **Email** (for notifications)
- Finally: **RazorPay** (for payments)

---

**Reference Files:**
- 📄 [ENV_VARIABLES_GUIDE.md](ENV_VARIABLES_GUIDE.md) - Complete technical reference
- 📄 [API_KEYS_REFERENCE.md](API_KEYS_REFERENCE.md) - How to get each key
- 📄 [ENVIRONMENT_SETUP_COMPLETE.md](ENVIRONMENT_SETUP_COMPLETE.md) - Full setup guide
- 📄 [GET_API_KEYS_GUIDE.md](GET_API_KEYS_GUIDE.md) - Step-by-step API key instructions
- 📄 [backend/.env.example](backend/.env.example) - Backend template
- 📄 [frontend/.env.local.example](frontend/.env.local.example) - Frontend template
