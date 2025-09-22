from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from oauth2_provider.contrib.rest_framework import TokenHasScope
from django.db import transaction
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from .models import Customer, Order
from .serializers import CustomerSerializer, OrderSerializer, OrderCreateSerializer
from .tasks import send_sms_notification


@extend_schema_view(
    list=extend_schema(
        summary="List all customers",
        description="Retrieve a paginated list of all customers in the system.",
        tags=['Customers'],
        responses={200: CustomerSerializer(many=True)},
        examples=[
            OpenApiExample(
                "Customer List Response",
                value={
                    "count": 2,
                    "next": None,
                    "previous": None,
                    "results": [
                        {
                            "id": "123e4567-e89b-12d3-a456-426614174000",
                            "name": "John Doe",
                            "code": "CUST001",
                            "phone_number": "+254700000000",
                            "email": "john@example.com",
                            "created_at": "2024-01-01T10:00:00Z",
                            "updated_at": "2024-01-01T10:00:00Z"
                        }
                    ]
                }
            )
        ]
    ),
    create=extend_schema(
        summary="Create a new customer",
        description="Create a new customer with unique code and contact information.",
        tags=['Customers'],
        request=CustomerSerializer,
        responses={201: CustomerSerializer},
        examples=[
            OpenApiExample(
                "Create Customer Request",
                value={
                    "name": "Jane Smith",
                    "code": "CUST002",
                    "phone_number": "+254700000001",
                    "email": "jane@example.com"
                }
            )
        ]
    )
)
class CustomerListCreateView(generics.ListCreateAPIView):
    """
    Customer management endpoint.
    
    Supports listing all customers and creating new customers.
    Requires OAuth2 authentication with appropriate scopes.
    """
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, TokenHasScope]
    required_scopes = ['read', 'write']

    def get_required_scopes(self):
        if self.request.method == 'GET':
            return ['read']
        return ['write']


@extend_schema_view(
    retrieve=extend_schema(
        summary="Get customer details",
        description="Retrieve detailed information about a specific customer by ID.",
        tags=['Customers'],
        responses={200: CustomerSerializer, 404: "Customer not found"}
    ),
    update=extend_schema(
        summary="Update customer",
        description="Update all fields of a customer.",
        tags=['Customers'],
        request=CustomerSerializer,
        responses={200: CustomerSerializer, 404: "Customer not found"}
    ),
    partial_update=extend_schema(
        summary="Partially update customer",
        description="Update specific fields of a customer.",
        tags=['Customers'],
        request=CustomerSerializer,
        responses={200: CustomerSerializer, 404: "Customer not found"}
    ),
    destroy=extend_schema(
        summary="Delete customer",
        description="Delete a customer from the system.",
        tags=['Customers'],
        responses={204: "Customer deleted successfully", 404: "Customer not found"}
    )
)
class CustomerDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Individual customer management.
    
    Supports retrieving, updating, and deleting specific customers.
    Customer is identified by UUID in the URL path.
    """
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, TokenHasScope]
    required_scopes = ['read', 'write']

    def get_required_scopes(self):
        if self.request.method == 'GET':
            return ['read']
        return ['write']


@extend_schema_view(
    list=extend_schema(
        summary="List all orders",
        description="Retrieve a paginated list of all orders with customer details.",
        tags=['Orders'],
        responses={200: OrderSerializer(many=True)},
        examples=[
            OpenApiExample(
                "Order List Response",
                value={
                    "count": 1,
                    "next": None,
                    "previous": None,
                    "results": [
                        {
                            "id": "123e4567-e89b-12d3-a456-426614174001",
                            "customer": "123e4567-e89b-12d3-a456-426614174000",
                            "customer_name": "John Doe",
                            "customer_code": "CUST001",
                            "item": "Product A",
                            "amount": "99.99",
                            "time": "2024-01-01T10:30:00Z",
                            "created_at": "2024-01-01T10:30:00Z",
                            "updated_at": "2024-01-01T10:30:00Z"
                        }
                    ]
                }
            )
        ]
    ),
    create=extend_schema(
        summary="Create a new order",
        description="Create a new order using customer code. Automatically sends SMS notification if customer has a phone number.",
        tags=['Orders'],
        request=OrderCreateSerializer,
        responses={201: OrderSerializer},
        examples=[
            OpenApiExample(
                "Create Order Request",
                value={
                    "customer_code": "CUST001",
                    "item": "Product B",
                    "amount": "149.99"
                }
            ),
            OpenApiExample(
                "Create Order Response",
                value={
                    "id": "123e4567-e89b-12d3-a456-426614174002",
                    "customer": "123e4567-e89b-12d3-a456-426614174000",
                    "customer_name": "John Doe",
                    "customer_code": "CUST001",
                    "item": "Product B",
                    "amount": "149.99",
                    "time": "2024-01-01T11:00:00Z",
                    "created_at": "2024-01-01T11:00:00Z",
                    "updated_at": "2024-01-01T11:00:00Z"
                }
            )
        ]
    )
)
class OrderListCreateView(generics.ListCreateAPIView):
    """
    Order management endpoint.
    
    Supports listing all orders and creating new orders.
    When creating orders, use customer_code instead of customer ID.
    SMS notifications are automatically sent to customers with phone numbers.
    """
    queryset = Order.objects.all()
    permission_classes = [IsAuthenticated, TokenHasScope]
    required_scopes = ['read', 'write']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return OrderSerializer

    def get_required_scopes(self):
        if self.request.method == 'GET':
            return ['read']
        return ['write']

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """Create order and trigger SMS notification"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        
        # Trigger SMS notification asynchronously
        if order.customer.phone_number:
            send_sms_notification.delay(order.id)
        
        # Return the created order with full details
        response_serializer = OrderSerializer(order)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    retrieve=extend_schema(
        summary="Get order details",
        description="Retrieve detailed information about a specific order by ID.",
        tags=['Orders'],
        responses={200: OrderSerializer, 404: "Order not found"}
    ),
    update=extend_schema(
        summary="Update order",
        description="Update all fields of an order. Note: customer cannot be changed after creation.",
        tags=['Orders'],
        request=OrderSerializer,
        responses={200: OrderSerializer, 404: "Order not found"}
    ),
    partial_update=extend_schema(
        summary="Partially update order",
        description="Update specific fields of an order. Note: customer cannot be changed after creation.",
        tags=['Orders'],
        request=OrderSerializer,
        responses={200: OrderSerializer, 404: "Order not found"}
    ),
    destroy=extend_schema(
        summary="Delete order",
        description="Delete an order from the system.",
        tags=['Orders'],
        responses={204: "Order deleted successfully", 404: "Order not found"}
    )
)
class OrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Individual order management.
    
    Supports retrieving, updating, and deleting specific orders.
    Order is identified by UUID in the URL path.
    """
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, TokenHasScope]
    required_scopes = ['read', 'write']

    def get_required_scopes(self):
        if self.request.method == 'GET':
            return ['read']
        return ['write']


@extend_schema(
    summary="List customer orders",
    description="Retrieve all orders for a specific customer.",
    tags=['Orders'],
    parameters=[
        OpenApiParameter(
            name='customer_id',
            type=OpenApiTypes.UUID,
            location=OpenApiParameter.PATH,
            description='UUID of the customer'
        )
    ],
    responses={200: OrderSerializer(many=True), 404: "Customer not found"},
    examples=[
        OpenApiExample(
            "Customer Orders Response",
            value={
                "count": 2,
                "next": None,
                "previous": None,
                "results": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174001",
                        "customer": "123e4567-e89b-12d3-a456-426614174000",
                        "customer_name": "John Doe",
                        "customer_code": "CUST001",
                        "item": "Product A",
                        "amount": "99.99",
                        "time": "2024-01-01T10:30:00Z",
                        "created_at": "2024-01-01T10:30:00Z",
                        "updated_at": "2024-01-01T10:30:00Z"
                    }
                ]
            }
        )
    ]
)
class CustomerOrdersView(generics.ListAPIView):
    """
    Customer-specific order listing.
    
    Retrieves all orders placed by a specific customer.
    Customer is identified by UUID in the URL path.
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, TokenHasScope]
    required_scopes = ['read']

    def get_queryset(self):
        customer_id = self.kwargs['customer_id']
        return Order.objects.filter(customer_id=customer_id)
