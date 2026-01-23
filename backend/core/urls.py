"""
Django URL configuration
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework import routers, status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

# API Root View
@api_view(['GET'])
def api_root(request):
    """API root endpoint that lists available endpoints"""
    return Response({
        'message': 'AI CRM API',
        'version': '1.0.0',
        'endpoints': {
            'auth': {
                'login': request.build_absolute_uri('/api/auth/login/'),
                'refresh': request.build_absolute_uri('/api/auth/refresh/'),
                'user': request.build_absolute_uri('/api/auth/user/'),
            },
            'crm': {
                'leads': request.build_absolute_uri('/api/leads/'),
                'deals': request.build_absolute_uri('/api/deals/'),
                'customers': request.build_absolute_uri('/api/customers/'),
                'contacts': request.build_absolute_uri('/api/contacts/'),
                'tasks': request.build_absolute_uri('/api/tasks/'),
                'activities': request.build_absolute_uri('/api/activities/'),
                'notes': request.build_absolute_uri('/api/notes/'),
                'attachments': request.build_absolute_uri('/api/attachments/'),
            },
            'docs': {
                'schema': request.build_absolute_uri('/api/schema/'),
                'swagger': request.build_absolute_uri('/api/docs/'),
            }
        }
    })

# API Router
router = routers.DefaultRouter()

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Root
    path('api/', api_root, name='api-root'),
    
    # API Endpoints
    path('api/', include(router.urls)),
    path('api/', include('apps.crm.urls')),
    path('api/', include('apps.auth.urls')),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema')),
    
    # Health Check
    path('health/', lambda request: {'status': 'ok'}, name='health'),
]
