"""
Auth app URLs
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.auth import views

router = DefaultRouter()
router.register(r'auth', views.AuthViewSet, basename='auth')
router.register(r'users', views.UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]
