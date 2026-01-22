# backend/apps/crm/models.py
"""
Core CRM Models: Companies, Users, Leads, Customers, Deals
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.search import SearchVectorField


class CompanyManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().select_related('owner')


class Company(models.Model):
    """Company/Organization model for multi-tenancy"""
    
    SUBSCRIPTION_CHOICES = [
        ('free', 'Free'),
        ('starter', 'Starter'),
        ('professional', 'Professional'),
        ('enterprise', 'Enterprise'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    website = models.URLField(blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    currency = models.CharField(max_length=3, default='USD')
    owner = models.OneToOneField('auth.User', on_delete=models.SET_NULL, null=True, related_name='owned_company')
    
    # SaaS
    subscription_plan = models.CharField(max_length=50, choices=SUBSCRIPTION_CHOICES, default='free')
    max_users = models.IntegerField(default=5)
    max_leads = models.IntegerField(default=1000)
    ai_tokens_monthly = models.IntegerField(default=10000)
    ai_tokens_used = models.IntegerField(default=0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
    objects = CompanyManager()
    
    class Meta:
        verbose_name_plural = "Companies"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['owner']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def can_add_users(self):
        """Check if company can add more users"""
        return self.user_set.filter(is_active=True).count() < self.max_users
    
    def can_add_leads(self):
        """Check if company reached lead limit"""
        return self.lead_set.filter(deleted_at__isnull=True).count() < self.max_leads
    
    def get_ai_tokens_remaining(self):
        """Get remaining AI tokens for the month"""
        return max(0, self.ai_tokens_monthly - self.ai_tokens_used)


class User(AbstractBaseUser):
    """Custom User model with company relationship"""
    
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('sales_exec', 'Sales Executive'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='sales_exec')
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    
    last_login = models.DateTimeField(blank=True, null=True)
    email_verified = models.BooleanField(default=False)
    email_verified_at = models.DateTimeField(blank=True, null=True)
    
    password_reset_token = models.CharField(max_length=255, blank=True)
    password_reset_expires = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name']
    
    class Meta:
        unique_together = ('company', 'email')
        verbose_name_plural = "Users"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.email
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_manager(self):
        return self.role == 'manager'
    
    def is_sales_exec(self):
        return self.role == 'sales_exec'


class Customer(models.Model):
    """Customer/Account model"""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('prospect', 'Prospect'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    website = models.URLField(blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_customers')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='active')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        unique_together = ('company', 'name')
        verbose_name_plural = "Customers"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['owner']),
        ]
    
    def __str__(self):
        return self.name


class Contact(models.Model):
    """Contact associated with a Customer"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='contacts')
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    phone_country_code = models.CharField(max_length=5, blank=True)
    
    is_primary = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "Contacts"
        ordering = ['-is_primary', 'first_name']
        indexes = [
            models.Index(fields=['customer', 'is_primary']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class Lead(models.Model):
    """Lead model with AI scoring"""
    
    STATUS_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('qualified', 'Qualified'),
        ('proposal', 'Proposal'),
        ('won', 'Won'),
        ('lost', 'Lost'),
        ('archived', 'Archived'),
    ]
    
    SOURCE_CHOICES = [
        ('website', 'Website'),
        ('api', 'API'),
        ('form', 'Form'),
        ('referral', 'Referral'),
        ('ads', 'Paid Ads'),
        ('organic', 'Organic'),
        ('manual', 'Manual Entry'),
    ]
    
    PRIORITY_CHOICES = [
        ('hot', 'Hot'),
        ('warm', 'Warm'),
        ('cold', 'Cold'),
    ]
    
    QUALIFICATION_CHOICES = [
        ('qualified', 'Qualified'),
        ('disqualified', 'Disqualified'),
        ('pending', 'Pending'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    company_name = models.CharField(max_length=255, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    title = models.CharField(max_length=100, blank=True)
    
    # Lead Status
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='new')
    source = models.CharField(max_length=50, choices=SOURCE_CHOICES, blank=True)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_leads')
    
    # AI Intelligence
    ai_score = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="0-100 lead score from AI"
    )
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        null=True,
        blank=True,
        help_text="Hot/Warm/Cold classification"
    )
    qualification_status = models.CharField(
        max_length=20,
        choices=QUALIFICATION_CHOICES,
        null=True,
        blank=True
    )
    
    is_duplicate = models.BooleanField(default=False)
    duplicate_of = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Additional Info
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default='USD')
    internal_notes = models.TextField(blank=True)
    
    is_archived = models.BooleanField(default=False)
    converted_to_customer_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "Leads"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['owner']),
            models.Index(fields=['-ai_score']),
            models.Index(fields=['priority']),
            models.Index(fields=['created_at']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def convert_to_customer(self, owner=None):
        """Convert lead to customer"""
        if not self.customer:
            self.customer = Customer.objects.create(
                company=self.company,
                name=self.company_name or self.full_name,
                owner=owner or self.owner,
                industry=self.industry
            )
        self.converted_to_customer_at = timezone.now()
        self.status = 'won'
        self.save()


class DealStage(models.Model):
    """Deal pipeline stages (customizable per company)"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='deal_stages')
    name = models.CharField(max_length=100)
    order = models.IntegerField(default=0)
    probability = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    color = models.CharField(max_length=7, default='#808080')  # Hex color
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('company', 'name')
        ordering = ['order']
        verbose_name_plural = "Deal Stages"
    
    def __str__(self):
        return f"{self.company.name} - {self.name}"


class Deal(models.Model):
    """Deal model with AI risk assessment"""
    
    RISK_LEVEL_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='deals')
    
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    # Deal Details
    stage = models.ForeignKey(DealStage, on_delete=models.SET_NULL, null=True)
    value = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    probability = models.IntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Win probability 0-100"
    )
    expected_close_date = models.DateField(null=True, blank=True)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='owned_deals')
    
    # AI Intelligence
    risk_score = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="AI risk score 0-100"
    )
    risk_level = models.CharField(
        max_length=20,
        choices=RISK_LEVEL_CHOICES,
        null=True,
        blank=True
    )
    forecast_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Weighted value (value * probability%)"
    )
    days_inactive = models.IntegerField(default=0)
    missed_follow_ups = models.IntegerField(default=0)
    
    # Status
    is_won = models.BooleanField(default=False)
    won_at = models.DateTimeField(null=True, blank=True)
    is_lost = models.BooleanField(default=False)
    lost_at = models.DateTimeField(null=True, blank=True)
    lost_reason = models.CharField(max_length=255, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "Deals"
        ordering = ['-expected_close_date', '-created_at']
        indexes = [
            models.Index(fields=['company', 'stage']),
            models.Index(fields=['owner']),
            models.Index(fields=['is_won']),
            models.Index(fields=['is_lost']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return self.title
    
    def calculate_forecast_value(self):
        """Calculate weighted forecast value"""
        self.forecast_value = self.value * (self.probability / 100)
        return self.forecast_value
    
    def mark_won(self):
        """Mark deal as won"""
        self.is_won = True
        self.won_at = timezone.now()
        self.is_lost = False
        self.lost_at = None
        self.save()
    
    def mark_lost(self, reason=''):
        """Mark deal as lost"""
        self.is_lost = True
        self.lost_at = timezone.now()
        self.lost_reason = reason
        self.is_won = False
        self.won_at = None
        self.save()
