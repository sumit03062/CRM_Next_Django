"""
Celery configuration for AI CRM
"""

import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('core')

# Load configuration from Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all registered Django apps
app.autodiscover_tasks()

# Celery Beat Schedule (Periodic Tasks)
app.conf.beat_schedule = {
    'score-leads-daily': {
        'task': 'apps.ai.tasks.score_all_leads',
        'schedule': crontab(hour=0, minute=0),  # Daily at midnight
    },
    'forecast-revenue-weekly': {
        'task': 'apps.ai.tasks.forecast_revenue_weekly',
        'schedule': crontab(day_of_week=0, hour=1, minute=0),  # Weekly on Monday at 1am
    },
    'send-reminders': {
        'task': 'apps.crm.tasks.send_task_reminders',
        'schedule': crontab(hour='*/4'),  # Every 4 hours
    },
}
