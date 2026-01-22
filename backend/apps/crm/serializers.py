# backend/apps/crm/serializers.py
"""
DRF Serializers for CRM Models
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from apps.crm.models import (
    Company, User, Customer, Contact, Lead, Deal, DealStage
)
from apps.crm.models_extended import Task, Activity, Note, Attachment, EmailTemplate, EmailLog


class UserSerializer(serializers.ModelSerializer):
    """User serializer"""
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'phone', 'role', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserCreateSerializer(serializers.ModelSerializer):
    """User creation serializer with password"""
    
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password', 'password_confirm', 'role']
    
    def validate(self, data):
        if data['password'] != data.pop('password_confirm'):
            raise serializers.ValidationError("Passwords don't match")
        return data
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class CompanySerializer(serializers.ModelSerializer):
    """Company serializer"""
    
    class Meta:
        model = Company
        fields = ['id', 'name', 'website', 'industry', 'timezone', 'currency', 
                 'subscription_plan', 'max_users', 'max_leads', 'created_at']
        read_only_fields = ['id', 'created_at', 'ai_tokens_used']


class CustomerSerializer(serializers.ModelSerializer):
    """Customer serializer"""
    
    owner_name = serializers.CharField(source='owner.full_name', read_only=True)
    
    class Meta:
        model = Customer
        fields = ['id', 'name', 'website', 'industry', 'owner', 'owner_name', 'status', 'created_at']
        read_only_fields = ['id', 'created_at']


class ContactSerializer(serializers.ModelSerializer):
    """Contact serializer"""
    
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Contact
        fields = ['id', 'customer', 'first_name', 'last_name', 'full_name', 'designation',
                 'email', 'phone', 'is_primary', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_full_name(self, obj):
        return obj.full_name


class LeadSerializer(serializers.ModelSerializer):
    """Lead serializer"""
    
    owner_name = serializers.CharField(source='owner.full_name', read_only=True)
    full_name = serializers.SerializerMethodField()
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    
    class Meta:
        model = Lead
        fields = ['id', 'customer', 'customer_name', 'first_name', 'last_name', 'full_name',
                 'email', 'phone', 'company_name', 'industry', 'title', 'status', 'source',
                 'owner', 'owner_name', 'ai_score', 'priority', 'qualification_status',
                 'is_duplicate', 'estimated_value', 'currency', 'notes', 'created_at', 'updated_at']
        read_only_fields = ['id', 'ai_score', 'priority', 'qualification_status', 'created_at', 'updated_at']
    
    def get_full_name(self, obj):
        return obj.full_name


class LeadDetailSerializer(LeadSerializer):
    """Detailed lead serializer with related objects"""
    
    notes = serializers.SerializerMethodField()
    activities = serializers.SerializerMethodField()
    tasks = serializers.SerializerMethodField()
    
    class Meta(LeadSerializer.Meta):
        fields = LeadSerializer.Meta.fields + ['notes', 'activities', 'tasks']
    
    def get_notes(self, obj):
        notes = obj.notes.all()[:10]
        return NoteSerializer(notes, many=True).data
    
    def get_activities(self, obj):
        activities = obj.activities.all()[:5]
        return ActivitySerializer(activities, many=True).data
    
    def get_tasks(self, obj):
        tasks = obj.tasks.filter(status='open')
        return TaskSerializer(tasks, many=True).data


class DealStageSerializer(serializers.ModelSerializer):
    """Deal stage serializer"""
    
    class Meta:
        model = DealStage
        fields = ['id', 'name', 'order', 'probability', 'color', 'created_at']
        read_only_fields = ['id', 'created_at']


class DealSerializer(serializers.ModelSerializer):
    """Deal serializer"""
    
    owner_name = serializers.CharField(source='owner.full_name', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    stage_name = serializers.CharField(source='stage.name', read_only=True)
    
    class Meta:
        model = Deal
        fields = ['id', 'customer', 'customer_name', 'title', 'description', 'stage',
                 'stage_name', 'value', 'currency', 'probability', 'expected_close_date',
                 'owner', 'owner_name', 'risk_score', 'risk_level', 'forecast_value',
                 'days_inactive', 'is_won', 'is_lost', 'created_at', 'updated_at']
        read_only_fields = ['id', 'risk_score', 'risk_level', 'forecast_value', 'days_inactive',
                           'created_at', 'updated_at']


class TaskSerializer(serializers.ModelSerializer):
    """Task serializer"""
    
    assigned_to_name = serializers.CharField(source='assigned_to.full_name', read_only=True)
    lead_title = serializers.CharField(source='lead.first_name', read_only=True)
    deal_title = serializers.CharField(source='deal.title', read_only=True)
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'assigned_to', 'assigned_to_name',
                 'priority', 'status', 'lead', 'lead_title', 'deal', 'deal_title',
                 'due_date', 'completed_at', 'is_ai_generated', 'created_at']
        read_only_fields = ['id', 'created_at']


class ActivitySerializer(serializers.ModelSerializer):
    """Activity serializer"""
    
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    
    class Meta:
        model = Activity
        fields = ['id', 'activity_type', 'title', 'description', 'content', 'user',
                 'user_name', 'lead', 'deal', 'customer', 'duration_minutes', 'attendees',
                 'ai_summary', 'ai_action_items', 'next_steps', 'created_at']
        read_only_fields = ['id', 'ai_summary', 'ai_action_items', 'next_steps', 'created_at']


class NoteSerializer(serializers.ModelSerializer):
    """Note serializer"""
    
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    
    class Meta:
        model = Note
        fields = ['id', 'content', 'user', 'user_name', 'is_internal',
                 'is_ai_generated', 'created_at']
        read_only_fields = ['id', 'created_at']


class AttachmentSerializer(serializers.ModelSerializer):
    """Attachment serializer"""
    
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    
    class Meta:
        model = Attachment
        fields = ['id', 'file_name', 'file_path', 'file_type', 'file_size',
                 'user', 'user_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class EmailTemplateSerializer(serializers.ModelSerializer):
    """Email template serializer"""
    
    class Meta:
        model = EmailTemplate
        fields = ['id', 'name', 'template_type', 'subject', 'body',
                 'is_ai_generated', 'is_default', 'created_at']
        read_only_fields = ['id', 'created_at']


class EmailLogSerializer(serializers.ModelSerializer):
    """Email log serializer"""
    
    template_name = serializers.CharField(source='template.name', read_only=True)
    
    class Meta:
        model = EmailLog
        fields = ['id', 'from_email', 'to_email', 'subject', 'status',
                 'template', 'template_name', 'sent_at', 'error_message', 'created_at']
        read_only_fields = ['id', 'sent_at', 'created_at']
