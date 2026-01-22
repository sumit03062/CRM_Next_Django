# backend/apps/ai/models.py
"""
AI App Models
"""

from django.db import models
from django.contrib.auth import get_user_model
from apps.crm.models import Company

User = get_user_model()


class AIRequest(models.Model):
    """Track AI API requests for logging and analytics"""
    
    FEATURE_CHOICES = [
        ('lead_scoring', 'Lead Scoring'),
        ('lead_qualification', 'Lead Qualification'),
        ('deal_risk', 'Deal Risk Assessment'),
        ('email_generation', 'Email Generation'),
        ('chat', 'Chat Assistant'),
        ('forecast', 'Revenue Forecast'),
        ('duplicate_detection', 'Duplicate Detection'),
        ('activity_summary', 'Activity Summary'),
    ]
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    feature = models.CharField(max_length=50, choices=FEATURE_CHOICES)
    prompt = models.TextField()
    response = models.TextField()
    tokens_used = models.IntegerField(default=0)
    cost = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', '-created_at']),
            models.Index(fields=['feature', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.feature} - {self.company.name}"


class AICache(models.Model):
    """Cache AI responses to reduce API calls"""
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    cache_key = models.CharField(max_length=255, unique=True)
    cache_type = models.CharField(max_length=50)
    data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'cache_type']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"{self.cache_type} - {self.cache_key}"


class AIUsageMetrics(models.Model):
    """Track AI usage metrics and costs"""
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='ai_metrics')
    date = models.DateField(auto_now_add=True)
    requests_count = models.IntegerField(default=0)
    tokens_used = models.IntegerField(default=0)
    total_cost = models.DecimalField(max_digits=12, decimal_places=6, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['company', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.company.name} - {self.date}"
