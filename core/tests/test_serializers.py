from django.test import TestCase
from core.serializers import CustomerSerializer, OrderSerializer, OrderCreateSerializer
from core.models import Customer, Order
from decimal import Decimal


class CustomerSerializerTest(TestCase):
    """Test cases for CustomerSerializer"""
    
    def setUp(self):
        self.customer_data = {
            'name': 'Test Customer',
            'code': 'TEST001',
            'phone_number': '+254700123456',
            'email': 'test@example.com'
        }
        
        self.customer = Customer.objects.create(**self.customer_data)
    
    def test_serialize_customer(self):
        """Test serializing a customer"""
        serializer = CustomerSerializer(self.customer)
        data = serializer.data
        
        self.assertEqual(data['name'], self.customer_data['name'])
        self.assertEqual(data['code'], self.customer_data['code'])
        self.assertEqual(data['phone_number'], self.customer_data['phone_number'])
        self.assertEqual(data['email'], self.customer_data['email'])
        self.assertIn('id', data)
        self.assertIn('created_at', data)
        self.assertIn('updated_at', data)
    
    def test_deserialize_customer(self):
        """Test deserializing customer data"""
        new_customer_data = {
            'name': 'New Customer',
            'code': 'NEW001',
            'phone_number': '+254700987654',
            'email': 'new@example.com'
        }
        
        serializer = CustomerSerializer(data=new_customer_data)
        self.assertTrue(serializer.is_valid())
        
        customer = serializer.save()
        self.assertEqual(customer.name, new_customer_data['name'])
        self.assertEqual(customer.code, new_customer_data['code'])
    
    def test_validate_duplicate_code(self):
        """Test validation of duplicate customer code"""
        duplicate_data = {
            'name': 'Duplicate Customer',
            'code': 'TEST001',  # Same as existing customer
            'phone_number': '+254700111111'
        }
        
        serializer = CustomerSerializer(data=duplicate_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('code', serializer.errors)


class OrderSerializerTest(TestCase):
    """Test cases for OrderSerializer"""
    
    def setUp(self):
        self.customer = Customer.objects.create(
            name='Test Customer',
            code='TEST001',
            phone_number='+254700123456'
        )
        
        self.order = Order.objects.create(
            customer=self.customer,
            item='Test Item',
            amount=Decimal('99.99')
        )
    
    def test_serialize_order(self):
        """Test serializing an order"""
        serializer = OrderSerializer(self.order)
        data = serializer.data
        
        self.assertEqual(data['item'], 'Test Item')
        self.assertEqual(float(data['amount']), 99.99)
        self.assertEqual(data['customer_name'], self.customer.name)
        self.assertEqual(data['customer_code'], self.customer.code)
        self.assertIn('id', data)
        self.assertIn('time', data)


class OrderCreateSerializerTest(TestCase):
    """Test cases for OrderCreateSerializer"""
    
    def setUp(self):
        self.customer = Customer.objects.create(
            name='Test Customer',
            code='TEST001',
            phone_number='+254700123456'
        )
    
    def test_create_order_with_customer_code(self):
        """Test creating order using customer code"""
        order_data = {
            'customer_code': 'TEST001',
            'item': 'New Item',
            'amount': '150.00'
        }
        
        serializer = OrderCreateSerializer(data=order_data)
        self.assertTrue(serializer.is_valid())
        
        order = serializer.save()
        self.assertEqual(order.customer, self.customer)
        self.assertEqual(order.item, 'New Item')
        self.assertEqual(order.amount, Decimal('150.00'))
    
    def test_validate_invalid_customer_code(self):
        """Test validation with invalid customer code"""
        order_data = {
            'customer_code': 'INVALID',
            'item': 'New Item',
            'amount': '150.00'
        }
        
        serializer = OrderCreateSerializer(data=order_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('customer_code', serializer.errors)
    
    def test_validate_negative_amount(self):
        """Test validation with negative amount"""
        order_data = {
            'customer_code': 'TEST001',
            'item': 'New Item',
            'amount': '-50.00'
        }
        
        serializer = OrderCreateSerializer(data=order_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('amount', serializer.errors)