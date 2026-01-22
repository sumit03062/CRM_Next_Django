"""
Django management command to initialize the database
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.crm.models import Company


class Command(BaseCommand):
    help = 'Initialize the CRM database with default data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-demo',
            action='store_true',
            help='Create demo company and data',
        )

    def handle(self, *args, **options):
        self.stdout.write('Initializing CRM database...')

        # Create default admin company if it doesn't exist
        admin_company, created = Company.objects.get_or_create(
            name='Default Company',
            defaults={
                'website': 'https://example.com',
                'industry': 'Technology',
                'subscription_plan': 'enterprise',
                'max_users': 100,
                'max_leads': 50000,
                'ai_tokens_monthly': 100000,
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created company: {admin_company.name}')
            )
        else:
            self.stdout.write(f'Company already exists: {admin_company.name}')

        if options['create_demo']:
            self.create_demo_data()

        self.stdout.write(
            self.style.SUCCESS('✓ Database initialization complete!')
        )

    def create_demo_data(self):
        """Create demo data for testing"""
        self.stdout.write('Creating demo data...')
        # Add demo data creation logic here
