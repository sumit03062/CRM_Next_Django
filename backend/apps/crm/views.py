# backend/apps/crm/views.py
"""
DRF Views/ViewSets for CRM Endpoints
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from django.db.models import Q
from apps.crm.models import Lead, Deal, Customer, Contact
from apps.crm.models_extended import Task, Activity, Note, Attachment
from apps.crm.serializers import (
    LeadSerializer, LeadDetailSerializer, DealSerializer, CustomerSerializer,
    ContactSerializer, TaskSerializer, ActivitySerializer, NoteSerializer, AttachmentSerializer
)
from apps.crm.permissions import IsCompanyMember, IsOwnerOrManager, CanModifyObject
from apps.ai.service import AIService, AIAssistant


class BaseViewSet(viewsets.ModelViewSet):
    """Base ViewSet with common functionality"""
    
    permission_classes = [IsAuthenticated, IsCompanyMember, CanModifyObject]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    def get_queryset(self):
        """Filter queryset by company"""
        return self.queryset.filter(company=self.request.user.company)
    
    def perform_create(self, serializer):
        """Auto-set company and owner"""
        serializer.save(company=self.request.user.company, created_by=self.request.user)


class LeadViewSet(BaseViewSet):
    """Lead CRUD + AI features"""
    
    queryset = Lead.objects.all()
    serializer_class = LeadSerializer
    filterset_fields = ['status', 'source', 'owner', 'priority']
    search_fields = ['first_name', 'last_name', 'email', 'company_name']
    ordering_fields = ['created_at', 'ai_score', 'estimated_value']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return LeadDetailSerializer
        return LeadSerializer
    
    @action(detail=True, methods=['post'])
    def score_lead(self, request, pk=None):
        """AI score lead"""
        lead = self.get_object()
        ai_service = AIService(request.user.company, request.user.id)
        
        result = ai_service.score_lead(lead)
        
        # Update lead with score
        lead.ai_score = result.get('score')
        lead.priority = result.get('priority')
        lead.save()
        
        return Response(result)
    
    @action(detail=True, methods=['post'])
    def qualify_lead(self, request, pk=None):
        """AI qualify lead"""
        lead = self.get_object()
        ai_service = AIService(request.user.company, request.user.id)
        
        result = ai_service.qualify_lead(lead)
        
        # Update lead qualification
        if result.get('is_qualified'):
            lead.qualification_status = 'qualified'
        else:
            lead.qualification_status = 'disqualified'
        lead.save()
        
        return Response(result)
    
    @action(detail=True, methods=['get'])
    def duplicates(self, request, pk=None):
        """Find duplicate leads"""
        lead = self.get_object()
        ai_service = AIService(request.user.company, request.user.id)
        
        duplicates = ai_service.detect_duplicates(lead)
        return Response({"duplicates": duplicates})
    
    @action(detail=True, methods=['post'])
    def merge_duplicate(self, request, pk=None):
        """Merge with duplicate lead"""
        lead = self.get_object()
        duplicate_id = request.data.get('duplicate_id')
        duplicate = get_object_or_404(Lead, id=duplicate_id)
        
        # Mark as duplicate
        duplicate.is_duplicate = True
        duplicate.duplicate_of = lead
        duplicate.save()
        
        return Response({"message": "Leads merged successfully"})
    
    @action(detail=True, methods=['post'])
    def convert_to_customer(self, request, pk=None):
        """Convert lead to customer"""
        lead = self.get_object()
        lead.convert_to_customer(request.user)
        
        return Response(LeadDetailSerializer(lead).data)


class DealViewSet(BaseViewSet):
    """Deal CRUD + AI features"""
    
    queryset = Deal.objects.all()
    serializer_class = DealSerializer
    filterset_fields = ['stage', 'owner', 'is_won', 'is_lost', 'risk_level']
    search_fields = ['title', 'customer__name']
    ordering_fields = ['created_at', 'expected_close_date', 'value', 'risk_score']
    ordering = ['-expected_close_date']
    
    @action(detail=True, methods=['post'])
    def assess_risk(self, request, pk=None):
        """AI assess deal risk"""
        deal = self.get_object()
        ai_service = AIService(request.user.company, request.user.id)
        
        result = ai_service.assess_deal_risk(deal)
        
        # Update deal risk
        deal.risk_score = result.get('risk_score')
        deal.risk_level = result.get('risk_level')
        deal.save()
        
        return Response(result)
    
    @action(detail=True, methods=['post'])
    def mark_won(self, request, pk=None):
        """Mark deal as won"""
        deal = self.get_object()
        deal.mark_won()
        
        return Response(DealSerializer(deal).data)
    
    @action(detail=True, methods=['post'])
    def mark_lost(self, request, pk=None):
        """Mark deal as lost"""
        deal = self.get_object()
        reason = request.data.get('reason', '')
        deal.mark_lost(reason)
        
        return Response(DealSerializer(deal).data)
    
    @action(detail=False, methods=['get'])
    def pipeline(self, request):
        """Get Kanban pipeline view"""
        from apps.crm.models import DealStage
        
        stages = DealStage.objects.filter(company=request.user.company).order_by('order')
        pipeline = {}
        
        for stage in stages:
            deals = Deal.objects.filter(
                company=request.user.company,
                stage=stage,
                is_won=False,
                is_lost=False
            )
            pipeline[stage.name] = DealSerializer(deals, many=True).data
        
        return Response(pipeline)
    
    @action(detail=False, methods=['get'])
    def forecast(self, request):
        """Get revenue forecast"""
        ai_service = AIService(request.user.company, request.user.id)
        forecast = ai_service.forecast_revenue(days_ahead=30)
        
        return Response(forecast)


class CustomerViewSet(BaseViewSet):
    """Customer CRUD"""
    
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    filterset_fields = ['status', 'owner']
    search_fields = ['name', 'industry']
    ordering = ['-created_at']


class ContactViewSet(BaseViewSet):
    """Contact CRUD"""
    
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer
    filterset_fields = ['customer', 'is_primary']
    search_fields = ['first_name', 'last_name', 'email']
    ordering = ['-created_at']


class TaskViewSet(BaseViewSet):
    """Task CRUD"""
    
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    filterset_fields = ['status', 'priority', 'assigned_to', 'lead', 'deal']
    search_fields = ['title', 'description']
    ordering_fields = ['due_date', 'created_at']
    ordering = ['due_date', '-created_at']
    
    @action(detail=True, methods=['post'])
    def mark_completed(self, request, pk=None):
        """Mark task as completed"""
        task = self.get_object()
        task.mark_completed()
        
        return Response(TaskSerializer(task).data)


class ActivityViewSet(BaseViewSet):
    """Activity CRUD + AI processing"""
    
    queryset = Activity.objects.all()
    serializer_class = ActivitySerializer
    filterset_fields = ['activity_type', 'user', 'lead', 'deal']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    def perform_create(self, serializer):
        """Create activity and process with AI if needed"""
        super().perform_create(serializer)
        
        activity = serializer.instance
        
        # AI processing
        if activity.activity_type in ['call', 'meeting'] and activity.content:
            ai_service = AIService(self.request.user.company, self.request.user.id)
            result = ai_service.summarize_activity(activity)
            
            activity.ai_summary = result.get('summary')
            activity.ai_action_items = result.get('action_items')
            activity.next_steps = result.get('next_steps')
            activity.save()


class NoteViewSet(BaseViewSet):
    """Note CRUD"""
    
    queryset = Note.objects.all()
    serializer_class = NoteSerializer
    filterset_fields = ['lead', 'deal', 'customer', 'is_internal']
    ordering = ['-created_at']


class AttachmentViewSet(BaseViewSet):
    """Attachment upload/download"""
    
    queryset = Attachment.objects.all()
    serializer_class = AttachmentSerializer
    filterset_fields = ['lead', 'deal', 'customer']
    ordering = ['-created_at']


class AIAssistantView(viewsets.ViewSet):
    """AI Chat Assistant"""
    
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def chat(self, request):
        """Chat with AI assistant"""
        message = request.data.get('message', '')
        
        if not message:
            return Response(
                {"error": "Message required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        assistant = AIAssistant(request.user.company, request.user.id)
        response = assistant.chat(message)
        
        return Response({"response": response})
