"""
Asynchronous tasks for CRM operations
"""

from celery import shared_task
from django.core.mail import send_mail
from apps.crm.models_extended import Task
from datetime import timedelta
from django.utils import timezone


@shared_task
def send_task_reminders():
    """Send email reminders for tasks due in the next 24 hours"""
    tomorrow = timezone.now() + timedelta(days=1)
    today = timezone.now()
    
    upcoming_tasks = Task.objects.filter(
        due_date__gte=today,
        due_date__lte=tomorrow,
        status='open'
    )
    
    for task in upcoming_tasks:
        if task.assigned_to and task.assigned_to.email:
            send_mail(
                subject=f'Reminder: {task.title}',
                message=f'You have a task due tomorrow: {task.title}',
                from_email='noreply@crm.local',
                recipient_list=[task.assigned_to.email],
                fail_silently=True,
            )
    
    return f'Sent reminders for {upcoming_tasks.count()} tasks'


@shared_task
def score_all_leads(company_id=None):
    """Score all leads in a company"""
    from apps.crm.models import Lead
    from apps.ai.service import AIService
    
    if company_id:
        leads = Lead.objects.filter(company_id=company_id, deleted_at__isnull=True)
    else:
        leads = Lead.objects.filter(deleted_at__isnull=True)
    
    scored = 0
    for lead in leads:
        try:
            ai_service = AIService(company_id=lead.company_id)
            ai_service.score_lead(lead.id)
            scored += 1
        except Exception as e:
            print(f'Error scoring lead {lead.id}: {str(e)}')
    
    return f'Scored {scored} leads'


@shared_task
def forecast_revenue_weekly(company_id=None):
    """Generate weekly revenue forecast"""
    from apps.ai.service import AIService
    
    if company_id:
        companies = [company_id]
    else:
        from apps.crm.models import Company
        companies = Company.objects.filter(is_active=True).values_list('id', flat=True)
    
    forecasted = 0
    for company_id in companies:
        try:
            ai_service = AIService(company_id=company_id)
            ai_service.forecast_revenue()
            forecasted += 1
        except Exception as e:
            print(f'Error forecasting for company {company_id}: {str(e)}')
    
    return f'Forecasted revenue for {forecasted} companies'
