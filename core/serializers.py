from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import Customer, Order


class CustomerSerializer(serializers.ModelSerializer):
    """
    Serializer for Customer model.
    
    Handles serialization and validation of customer data including
    name, unique code, phone number, and email address.
    """
    
    class Meta:
        model = Customer
        fields = ['id', 'name', 'code', 'phone_number', 'email', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
        
    def to_representation(self, instance):
        """Add custom representation with examples for documentation"""
        data = super().to_representation(instance)
        return data

    def validate_code(self, value):
        """Ensure customer code is unique"""
        queryset = Customer.objects.filter(code=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError("Customer with this code already exists.")
        return value


class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for Order model with customer details.
    
    Includes customer information (name and code) for complete order representation.
    Used for displaying order details and listing orders.
    """
    customer_name = serializers.CharField(source='customer.name', read_only=True, 
                                        help_text="Name of the customer who placed the order")
    customer_code = serializers.CharField(source='customer.code', read_only=True,
                                        help_text="Unique code of the customer")
    
    class Meta:
        model = Order
        fields = ['id', 'customer', 'customer_name', 'customer_code', 'item', 'amount', 'time', 'created_at', 'updated_at']
        read_only_fields = ['id', 'time', 'created_at', 'updated_at']

    def validate_amount(self, value):
        """Ensure amount is positive"""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new orders.
    
    Uses customer_code to identify the customer instead of customer ID.
    This makes it easier for clients to create orders without knowing
    the internal customer UUID.
    """
    customer_code = serializers.CharField(
        write_only=True,
        help_text="Unique code of the customer placing the order",
        style={'placeholder': 'CUST001'}
    )
    
    class Meta:
        model = Order
        fields = ['customer_code', 'item', 'amount']

    def validate_customer_code(self, value):
        """Validate that customer exists"""
        try:
            Customer.objects.get(code=value)
        except Customer.DoesNotExist:
            raise serializers.ValidationError("Customer with this code does not exist.")
        return value

    def validate_amount(self, value):
        """Ensure amount is positive"""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def create(self, validated_data):
        """Create order with customer lookup"""
        customer_code = validated_data.pop('customer_code')
        customer = Customer.objects.get(code=customer_code)
        validated_data['customer'] = customer
        return super().create(validated_data)