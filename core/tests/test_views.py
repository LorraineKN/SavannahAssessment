from django.urls import reverse
from rest_framework import status
from core.tests.base_test import BaseTestCase
from core.models import Customer, Order
from decimal import Decimal


class CustomerViewTest(BaseTestCase):
    """Test cases for Customer API views"""
    
    def test_list_customers(self):
        """Test listing customers"""
        url = reverse('customer-list-create')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['name'], 'Test Customer')
    
    def test_create_customer(self):
        """Test creating a new customer"""
        url = reverse('customer-list-create')
        data = {
            'name': 'New Customer',
            'code': 'NEW001',
            'phone_number': '+254700111111',
            'email': 'new@example.com'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'New Customer')
        self.assertEqual(response.data['code'], 'NEW001')
        
        # Verify customer was created in database
        customer = Customer.objects.get(code='NEW001')
        self.assertEqual(customer.name, 'New Customer')
    
    def test_get_customer_detail(self):
        """Test retrieving a specific customer"""
        url = reverse('customer-detail', kwargs={'pk': self.customer.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.customer.name)
        self.assertEqual(response.data['code'], self.customer.code)
    
    def test_update_customer(self):
        """Test updating a customer"""
        url = reverse('customer-detail', kwargs={'pk': self.customer.id})
        data = {
            'name': 'Updated Customer',
            'code': self.customer.code,
            'phone_number': self.customer.phone_number,
            'email': 'updated@example.com'
        }
        
        response = self.client.put(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Updated Customer')
        self.assertEqual(response.data['email'], 'updated@example.com')
    
    def test_delete_customer(self):
        """Test deleting a customer"""
        url = reverse('customer-detail', kwargs={'pk': self.customer.id})
        response = self.client.delete(url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Customer.objects.filter(id=self.customer.id).exists())


class OrderViewTest(BaseTestCase):
    """Test cases for Order API views"""
    
    def test_list_orders(self):
        """Test listing orders"""
        url = reverse('order-list-create')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['item'], 'Test Item')
    
    def test_create_order(self):
        """Test creating a new order"""
        url = reverse('order-list-create')
        data = {
            'customer_code': self.customer.code,
            'item': 'New Item',
            'amount': '150.00'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['item'], 'New Item')
        self.assertEqual(float(response.data['amount']), 150.00)
        self.assertEqual(str(response.data['customer']), str(self.customer.id))
    
    def test_create_order_invalid_customer(self):
        """Test creating order with invalid customer code"""
        url = reverse('order-list-create')
        data = {
            'customer_code': 'INVALID',
            'item': 'New Item',
            'amount': '150.00'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('customer_code', response.data)
    
    def test_create_order_negative_amount(self):
        """Test creating order with negative amount"""
        url = reverse('order-list-create')
        data = {
            'customer_code': self.customer.code,
            'item': 'New Item',
            'amount': '-50.00'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('amount', response.data)
    
    def test_get_order_detail(self):
        """Test retrieving a specific order"""
        url = reverse('order-detail', kwargs={'pk': self.order.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['item'], self.order.item)
        self.assertEqual(float(response.data['amount']), float(self.order.amount))
    
    def test_get_customer_orders(self):
        """Test retrieving orders for a specific customer"""
        # Create additional order for the same customer
        Order.objects.create(
            customer=self.customer,
            item='Another Item',
            amount=Decimal('75.00')
        )
        
        url = reverse('customer-orders', kwargs={'customer_id': self.customer.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)


class AuthenticationTest(BaseTestCase):
    """Test cases for authentication"""
    
    def test_unauthenticated_request(self):
        """Test that unauthenticated requests are rejected"""
        client_no_auth = self.client_class()
        url = reverse('customer-list-create')
        
        response = client_no_auth.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)