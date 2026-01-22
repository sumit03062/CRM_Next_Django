# backend/apps/crm/models_extended.py
"""
Extended CRM Models: Tasks, Activities, Notes, Attachments
"""

import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Task(models.Model):
    """Task management model"""
    
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('normal', 'Normal'),
        ('low', 'Low'),
    ]
    
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('Company', on_delete=models.CASCADE)
    
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    assigned_to = models.ForeignKey('User', on_delete=models.CASCADE, related_name='assigned_tasks')
    created_by = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, related_name='created_tasks')
    
    priority = models.CharField(max_length=50, choices=PRIORITY_CHOICES, default='normal')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='open')
    
    # Linking
    lead = models.ForeignKey('Lead', on_delete=models.CASCADE, null=True, blank=True, related_name='tasks')
    deal = models.ForeignKey('Deal', on_delete=models.CASCADE, null=True, blank=True, related_name='tasks')
    customer = models.ForeignKey('Customer', on_delete=models.CASCADE, null=True, blank=True, related_name='tasks')
    
    # Dates
    due_date = models.DateTimeField(null=True, blank=True)
    reminded_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    is_ai_generated = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Tasks"
        ordering = ['due_date', '-created_at']
        indexes = [
            models.Index(fields=['company', 'assigned_to']),
            models.Index(fields=['status']),
            models.Index(fields=['due_date']),
        ]
    
    def __str__(self):
        return self.title
    
    def mark_completed(self):
        self.status = 'completed'
        self.completed_at = models.F('updated_at')
        self.save()


class Activity(models.Model):
    """Activity tracking (calls, meetings, emails, notes)"""
    
    ACTIVITY_TYPE_CHOICES = [
        ('call', 'Call'),
        ('meeting', 'Meeting'),
        ('email', 'Email'),
        ('note', 'Note'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('Company', on_delete=models.CASCADE)
    user = models.ForeignKey('User', on_delete=models.CASCADE)
    
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPE_CHOICES)
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    content = models.TextField(blank=True)
    
    # Linking (one should be set)
    lead = models.ForeignKey('Lead', on_delete=models.CASCADE, null=True, blank=True, related_name='activities')
    deal = models.ForeignKey('Deal', on_delete=models.CASCADE, null=True, blank=True, related_name='activities')
    customer = models.ForeignKey('Customer', on_delete=models.CASCADE, null=True, blank=True, related_name='activities')
    contact = models.ForeignKey('Contact', on_delete=models.CASCADE, null=True, blank=True)
    
    # Activity Metadata
    duration_minutes = models.IntegerField(null=True, blank=True)
    attendees = models.JSONField(default=list, help_text="List of attendee names/emails")
    
    # AI Processing
    ai_summary = models.TextField(blank=True, help_text="AI-generated summary")
    ai_action_items = models.JSONField(default=list, help_text="AI-extracted action items")
    next_steps = models.TextField(blank=True, help_text="AI-suggested next steps")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Activities"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user']),
            models.Index(fields=['activity_type']),
            models.Index(fields=['lead']),
            models.Index(fields=['deal']),
        ]
    
    def __str__(self):
        return f"{self.get_activity_type_display()} - {self.title}"


class Note(models.Model):
    """Internal notes attached to CRM entities"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('Company', on_delete=models.CASCADE)
    user = models.ForeignKey('User', on_delete=models.CASCADE)
    
    content = models.TextField()
    
    # Linking
    lead = models.ForeignKey('Lead', on_delete=models.CASCADE, null=True, blank=True, related_name='notes')
    deal = models.ForeignKey('Deal', on_delete=models.CASCADE, null=True, blank=True, related_name='notes')
    customer = models.ForeignKey('Customer', on_delete=models.CASCADE, null=True, blank=True, related_name='notes')
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, null=True, blank=True)
    
    is_internal = models.BooleanField(default=True)
    is_ai_generated = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Notes"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Note by {self.user.email}"


class Attachment(models.Model):
    """File attachments to CRM entities"""
    
    FILE_TYPE_CHOICES = [
        ('pdf', 'PDF'),
        ('image', 'Image'),
        ('document', 'Document'),
        ('spreadsheet', 'Spreadsheet'),
        ('video', 'Video'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('Company', on_delete=models.CASCADE)
    user = models.ForeignKey('User', on_delete=models.CASCADE)
    
    file_name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)  # S3 path
    file_type = models.CharField(max_length=50, choices=FILE_TYPE_CHOICES, blank=True)
    file_size = models.IntegerField(help_text="File size in bytes")
    
    # Linking
    lead = models.ForeignKey('Lead', on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    deal = models.ForeignKey('Deal', on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    customer = models.ForeignKey('Customer', on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    note = models.ForeignKey(Note, on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    
    created_at = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Attachments"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.file_name


class EmailTemplate(models.Model):
    """Email templates for communication"""
    
    TEMPLATE_TYPE_CHOICES = [
        ('cold_outreach', 'Cold Outreach'),
        ('follow_up', 'Follow-up'),
        ('proposal', 'Proposal'),
        ('re_engagement', 'Re-engagement'),
        ('general', 'General'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('Company', on_delete=models.CASCADE)
    
    name = models.CharField(max_length=255)
    template_type = models.CharField(max_length=50, choices=TEMPLATE_TYPE_CHOICES)
    subject = models.CharField(max_length=255)
    body = models.TextField()
    
    is_ai_generated = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False)
    
    created_by = models.ForeignKey('User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Email Templates"
        unique_together = ('company', 'name')
    
    def __str__(self):
        return self.name


class EmailLog(models.Model):
    """Log of sent emails for tracking"""
    
    STATUS_CHOICES = [
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('bounced', 'Bounced'),
        ('opened', 'Opened'),
        ('clicked', 'Clicked'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('Company', on_delete=models.CASCADE)
    
    from_email = models.EmailField()
    to_email = models.EmailField()
    cc_emails = models.TextField(blank=True)  # Comma-separated
    bcc_emails = models.TextField(blank=True)
    
    subject = models.CharField(max_length=255)
    body = models.TextField()
    
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='sent')
    sent_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Linking
    lead = models.ForeignKey('Lead', on_delete=models.CASCADE, null=True, blank=True)
    deal = models.ForeignKey('Deal', on_delete=models.CASCADE, null=True, blank=True)
    contact = models.ForeignKey('Contact', on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey('User', on_delete=models.CASCADE, null=True, blank=True)
    template = models.ForeignKey(EmailTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Email Logs"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['to_email']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.to_email} - {self.subject}"
