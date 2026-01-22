# backend/apps/crm/urls.py
"""
CRM API URLs
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.crm import views

router = DefaultRouter()
router.register(r'leads', views.LeadViewSet, basename='lead')
router.register(r'deals', views.DealViewSet, basename='deal')
router.register(r'customers', views.CustomerViewSet, basename='customer')
router.register(r'contacts', views.ContactViewSet, basename='contact')
router.register(r'tasks', views.TaskViewSet, basename='task')
router.register(r'activities', views.ActivityViewSet, basename='activity')
router.register(r'notes', views.NoteViewSet, basename='note')
router.register(r'attachments', views.AttachmentViewSet, basename='attachment')
router.register(r'ai-assistant', views.AIAssistantView, basename='ai-assistant')

urlpatterns = [
    # JWT Auth Endpoints
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # CRM Endpoints
    path('', include(router.urls)),
]

