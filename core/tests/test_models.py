from django.test import TestCase
from django.core.exceptions import ValidationError
from core.models import Customer, Order
from decimal import Decimal


class CustomerModelTest(TestCase):
    """Test cases for Customer model"""
    
    def test_create_customer(self):
        """Test creating a customer"""
        customer = Customer.objects.create(
            name='John Doe',
            code='CUST001',
            phone_number='+254700123456',
            email='john@example.com'
        )
        
        self.assertEqual(customer.name, 'John Doe')
        self.assertEqual(customer.code, 'CUST001')
        self.assertEqual(customer.phone_number, '+254700123456')
        self.assertEqual(customer.email, 'john@example.com')
        self.assertIsNotNone(customer.id)
        self.assertIsNotNone(customer.created_at)
        self.assertIsNotNone(customer.updated_at)
    
    def test_customer_str_representation(self):
        """Test customer string representation"""
        customer = Customer.objects.create(
            name='Jane Doe',
            code='CUST002'
        )
        
        self.assertEqual(str(customer), 'Jane Doe (CUST002)')
    
    def test_customer_code_unique(self):
        """Test that customer code must be unique"""
        Customer.objects.create(name='Customer 1', code='UNIQUE001')
        
        with self.assertRaises(Exception):
            Customer.objects.create(name='Customer 2', code='UNIQUE001')


class OrderModelTest(TestCase):
    """Test cases for Order model"""
    
    def setUp(self):
        self.customer = Customer.objects.create(
            name='Test Customer',
            code='TEST001'
        )
    
    def test_create_order(self):
        """Test creating an order"""
        order = Order.objects.create(
            customer=self.customer,
            item='Test Product',
            amount=Decimal('99.99')
        )
        
        self.assertEqual(order.customer, self.customer)
        self.assertEqual(order.item, 'Test Product')
        self.assertEqual(order.amount, Decimal('99.99'))
        self.assertIsNotNone(order.id)
        self.assertIsNotNone(order.time)
        self.assertIsNotNone(order.created_at)
        self.assertIsNotNone(order.updated_at)
    
    def test_order_str_representation(self):
        """Test order string representation"""
        order = Order.objects.create(
            customer=self.customer,
            item='Laptop',
            amount=Decimal('1500.00')
        )
        
        expected_str = f'Order Laptop - {self.customer.name} - $1500.00'
        self.assertEqual(str(order), expected_str)
    
    def test_customer_orders_relationship(self):
        """Test the relationship between customer and orders"""
        order1 = Order.objects.create(
            customer=self.customer,
            item='Item 1',
            amount=Decimal('50.00')
        )
        order2 = Order.objects.create(
            customer=self.customer,
            item='Item 2',
            amount=Decimal('75.00')
        )
        
        self.assertEqual(self.customer.orders.count(), 2)
        self.assertIn(order1, self.customer.orders.all())
        self.assertIn(order2, self.customer.orders.all())