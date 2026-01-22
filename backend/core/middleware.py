# backend/core/middleware.py
"""
Custom middleware for CRM system
"""

from django.utils.deprecation import MiddlewareMixin


class CompanyContextMiddleware(MiddlewareMixin):
    """
    Middleware to attach company context to requests
    """
    
    def process_request(self, request):
        """
        Add company context to request based on user
        """
        if request.user.is_authenticated:
            try:
                # Get company from user
                if hasattr(request.user, 'company'):
                    request.company = request.user.company
            except Exception:
                pass
        return None
