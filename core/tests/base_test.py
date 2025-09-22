from django.test import TestCase
from django.contrib.auth.models import User
from oauth2_provider.models import Application, AccessToken
from rest_framework.test import APIClient
from core.models import Customer, Order


class BaseTestCase(TestCase):
    """Base test case with common setup for authentication"""
    
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create OAuth2 application
        self.application = Application.objects.create(
            name="Test Application",
            user=self.user,
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
        )
        
        # Create access token
        from django.utils import timezone
        from datetime import timedelta
        
        self.access_token = AccessToken.objects.create(
            user=self.user,
            scope='read write',
            expires=timezone.now() + timedelta(hours=1),
            token='test-access-token',
            application=self.application
        )
        
        # Setup API client
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION='Bearer test-access-token')
        
        # Create test customer
        self.customer = Customer.objects.create(
            name='Test Customer',
            code='TEST001',
            phone_number='+254700000000',
            email='customer@example.com'
        )
        
        # Create test order
        self.order = Order.objects.create(
            customer=self.customer,
            item='Test Item',
            amount=100.00
        )