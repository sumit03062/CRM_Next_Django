# backend/apps/crm/permissions.py
"""
Custom DRF Permissions for RBAC
"""

from rest_framework import permissions


class IsAuthenticated(permissions.IsAuthenticated):
    """Base authenticated permission"""
    pass


class IsAdmin(permissions.BasePermission):
    """Only admins can access"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_admin()


class IsAdminOrManager(permissions.BasePermission):
    """Admin or manager can access"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            request.user.is_admin() or request.user.is_manager()
        )


class IsCompanyMember(permissions.BasePermission):
    """User must be member of the same company"""
    
    def has_object_permission(self, request, view, obj):
        return obj.company_id == request.user.company_id


class IsOwnerOrManager(permissions.BasePermission):
    """User is owner or manager of same company"""
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Admin and manager have access to all
        if user.is_admin() or user.is_manager():
            return obj.company_id == user.company_id
        
        # Sales exec only sees own assigned items
        return obj.owner_id == user.id and obj.company_id == user.company_id


class HasAITokens(permissions.BasePermission):
    """Check if company has AI tokens remaining"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        remaining = request.user.company.get_ai_tokens_remaining()
        return remaining > 100  # Minimum 100 tokens required


class CanModifyObject(permissions.BasePermission):
    """Check if user can modify object"""
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        if request.method in permissions.SAFE_METHODS:
            # Read access - must be company member
            return obj.company_id == user.company_id
        
        # Write access
        if user.is_admin():
            return obj.company_id == user.company_id
        
        if user.is_manager():
            # Manager can modify team's items
            return obj.company_id == user.company_id
        
        # Sales exec can only modify own items
        if hasattr(obj, 'owner_id'):
            return obj.owner_id == user.id and obj.company_id == user.company_id
        
        return False
