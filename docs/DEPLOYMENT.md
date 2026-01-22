# Deployment Guide

## Local Development Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis 7+ (optional for Celery)
- Docker & Docker Compose (recommended)

### Quick Start with Docker Compose

1. **Clone Repository**
```bash
git clone https://github.com/yourorg/ai-crm-system.git
cd ai-crm-system
```

2. **Create Environment File**
```bash
cp .env.example .env
```

3. **Configure .env**
```env
# Django
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=crm_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0

# OpenAI
OPENAI_API_KEY=sk-...

# RazorPay
RAZORPAY_KEY_ID=...
RAZORPAY_KEY_SECRET=...

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

4. **Start Services**
```bash
docker-compose up -d
```

5. **Run Migrations**
```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

6. **Access Application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api
- Admin Panel: http://localhost:8000/admin

---

## Manual Setup (Without Docker)

### Backend Setup

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r backend/requirements.txt

# 3. Run migrations
cd backend
python manage.py migrate

# 4. Create superuser
python manage.py createsuperuser

# 5. Start development server
python manage.py runserver
```

### Frontend Setup

```bash
# 1. Install dependencies
cd frontend
npm install

# 2. Start development server
npm run dev

# Open http://localhost:3000
```

---

## Production Deployment

### Option 1: Vercel + Heroku

#### Frontend Deployment (Vercel)

1. **Connect Repository**
```bash
npm i -g vercel
vercel login
vercel --prod
```

2. **Environment Variables**
```
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

3. **Automatic Deployments**
- Enable automatic deployments on GitHub push

#### Backend Deployment (Heroku)

1. **Setup Heroku**
```bash
heroku login
heroku create your-crm-api
```

2. **Configure Procfile**
```
web: gunicorn core.wsgi:application --log-file -
release: python manage.py migrate
worker: celery -A core worker -l info
```

3. **Set Environment Variables**
```bash
heroku config:set DJANGO_SECRET_KEY=your-secret-key
heroku config:set DATABASE_URL=postgresql://...
heroku config:set OPENAI_API_KEY=sk-...
```

4. **Deploy**
```bash
git push heroku main
```

### Option 2: AWS Deployment

#### ECS (Elastic Container Service)

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  backend:
    image: yourregistry.dkr.ecr.us-east-1.amazonaws.com/crm-backend:latest
    environment:
      - DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY}
      - DATABASE_URL=${DATABASE_URL}
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis

  frontend:
    image: yourregistry.dkr.ecr.us-east-1.amazonaws.com/crm-frontend:latest
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=https://api.yourdomain.com

  db:
    image: postgres:14
    volumes:
      - db_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=${DB_NAME}
      - POSTGRES_PASSWORD=${DB_PASSWORD}

  redis:
    image: redis:7
    ports:
      - "6379:6379"

  celery:
    image: yourregistry.dkr.ecr.us-east-1.amazonaws.com/crm-backend:latest
    command: celery -A core worker -l info
    depends_on:
      - redis
      - db

volumes:
  db_data:
```

#### Steps

1. **Build Docker Images**
```bash
docker build -t crm-backend:latest backend/
docker build -t crm-frontend:latest frontend/
```

2. **Push to ECR**
```bash
aws ecr get-login-password --region us-east-1 | docker login \
  --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

docker tag crm-backend:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/crm-backend:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/crm-backend:latest

docker tag crm-frontend:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/crm-frontend:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/crm-frontend:latest
```

3. **Create ECS Task Definition**
```json
{
  "family": "crm-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "crm-backend",
      "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/crm-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DJANGO_SETTINGS_MODULE",
          "value": "core.settings"
        }
      ],
      "secrets": [
        {
          "name": "DJANGO_SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:django-key"
        }
      ]
    }
  ]
}
```

4. **Create ECS Service**
```bash
aws ecs create-service \
  --cluster crm-cluster \
  --service-name crm-backend \
  --task-definition crm-backend \
  --desired-count 2 \
  --launch-type FARGATE \
  --load-balancers targetGroupArn=arn:aws:...,containerName=crm-backend,containerPort=8000
```

### Option 3: DigitalOcean App Platform

1. **Create .do/app.yaml**
```yaml
name: ai-crm
services:
- name: api
  github:
    repo: yourorg/ai-crm-system
    branch: main
  build_command: pip install -r backend/requirements.txt && python manage.py migrate
  http_port: 8000
  env:
  - key: DJANGO_SECRET_KEY
    scope: RUN_AND_BUILD_TIME
    value: ${DJANGO_SECRET_KEY}

- name: web
  github:
    repo: yourorg/ai-crm-system
    branch: main
  source_dir: frontend
  build_command: npm install && npm run build
  http_port: 3000
  envs:
  - key: NEXT_PUBLIC_API_URL
    value: https://${api.hostname}

databases:
- name: db
  engine: PG
  version: "14"
  production: true

static_sites:
- name: frontend
  source_dir: frontend/.next
```

2. **Deploy**
```bash
doctl apps create --spec .do/app.yaml
```

---

## Database Setup (Supabase)

### Create Database

1. **Sign up at supabase.com**

2. **Create Project**
   - Region: Choose closest to users
   - Database: PostgreSQL 14

3. **Get Connection String**
```
postgresql://username:password@host:5432/dbname
```

4. **Run Schema**
```bash
psql postgresql://user:pass@host:5432/db -f database/schema.sql
psql postgresql://user:pass@host:5432/db -f database/rls-policies.sql
```

5. **Enable Row Level Security**
   - In Supabase dashboard: Auth > Policies
   - Enable RLS for all tables
   - Set policies for multi-tenancy

### Backup & Recovery

```bash
# Backup
pg_dump postgresql://user:pass@host:5432/db > backup.sql

# Restore
psql postgresql://user:pass@host:5432/db < backup.sql
```

---

## CI/CD Pipeline

### GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r backend/requirements.txt
    
    - name: Run tests
      env:
        DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
      run: |
        cd backend
        pytest

  test-frontend:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Node
      uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install dependencies
      run: |
        cd frontend
        npm install
    
    - name: Run tests
      run: |
        cd frontend
        npm run test

  deploy:
    needs: [test-backend, test-frontend]
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to Vercel
      env:
        VERCEL_TOKEN: ${{ secrets.VERCEL_TOKEN }}
      run: |
        cd frontend
        vercel --prod --token $VERCEL_TOKEN
    
    - name: Deploy to Heroku
      env:
        HEROKU_API_KEY: ${{ secrets.HEROKU_API_KEY }}
      run: |
        heroku login --api-key $HEROKU_API_KEY
        git push heroku main
```

---

## Security Checklist

### Pre-Production
- [ ] Change all default passwords
- [ ] Set DEBUG=False
- [ ] Rotate SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Set SECURE_SSL_REDIRECT=True
- [ ] Configure CORS properly
- [ ] Set up firewall rules
- [ ] Enable database backups
- [ ] Configure rate limiting
- [ ] Set up monitoring/logging
- [ ] Enable 2FA for admin accounts
- [ ] Run security audit (bandit, safety)

### Production
- [ ] Monitor error logs (Sentry)
- [ ] Monitor performance (New Relic/DataDog)
- [ ] Set up uptime monitoring
- [ ] Regular security updates
- [ ] Penetration testing
- [ ] DDoS protection
- [ ] WAF (Web Application Firewall)
- [ ] Database encryption at rest
- [ ] Regular backups
- [ ] Incident response plan

---

## Monitoring & Logging

### Application Monitoring

```python
# settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn=os.getenv('SENTRY_DSN'),
    integrations=[DjangoIntegration()],
    traces_sample_rate=0.1,
    send_default_pii=False
)
```

### Log Aggregation

```yaml
# docker-compose.yml
services:
  logstash:
    image: docker.elastic.co/logstash/logstash:7.14.0
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf
    ports:
      - "5000:5000"
```

### Alerting

Setup alerts for:
- High error rate (>5%)
- API latency (>1000ms)
- Database connection errors
- Celery task failures
- AI token usage (>80% quota)
- Authentication failures
- Failed deployments

---

## Scaling Considerations

### Horizontal Scaling
```bash
# Scale backend workers
heroku ps:scale web=3

# Scale Celery workers
heroku ps:scale worker=2
```

### Database Optimization
```sql
-- Create indexes
CREATE INDEX idx_leads_company_status ON leads(company_id, status);
CREATE INDEX idx_deals_owner_stage ON deals(owner_id, stage_id);

-- Connection pooling
PgBouncer (pool_mode=transaction, max_client_conn=1000)

-- Replication
Read replicas for high-volume reads
```

### Caching Strategy
- Redis for: sessions, API responses, forecasts
- CDN for: static assets, images
- Browser cache: 1 day for assets
- Server cache: 6 hours for forecasts

---

## Troubleshooting

### Database Connection Issues
```bash
# Test connection
psql postgresql://user:pass@host:5432/db -c "SELECT 1"

# Check logs
docker logs crm_db

# Reset migrations
python manage.py migrate zero
python manage.py migrate
```

### Celery Tasks Not Running
```bash
# Check Celery status
celery -A core inspect active

# Monitor Celery
flower --app=core

# Purge queue
celery -A core purge
```

### High Memory Usage
```bash
# Check memory
docker stats

# Optimize queries
django-extensions shell_plus --print-sql

# Set cache limits
CACHES['default']['TIMEOUT'] = 300
```

---

## Rollback Procedure

```bash
# Identify last working version
git log --oneline

# Rollback code
git revert HEAD

# Rollback database
psql < previous_backup.sql

# Restart services
docker-compose restart

# Verify deployment
curl https://api.yourdomain.com/health
```

---

## Maintenance

### Daily
- Monitor error logs
- Check database size
- Verify backups completed

### Weekly
- Review performance metrics
- Update dependencies (security patches only)
- Check disk space

### Monthly
- Performance optimization review
- Security audit
- Backup testing
- Disaster recovery drills

### Quarterly
- Major version updates
- Capacity planning
- Cost optimization
- Security penetration test
