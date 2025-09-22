from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.core.management import call_command
from oauth2_provider.models import Application
from core.models import Customer, Order
from decimal import Decimal
from datetime import datetime, timedelta
import json
import os


class Command(BaseCommand):
    help = 'Load sample data for development and testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before loading',
        )
        parser.add_argument(
            '--fixtures-only',
            action='store_true',
            help='Load only from fixtures/sample_data.json',
        )
        parser.add_argument(
            '--extended',
            action='store_true',
            help='Load extended sample data with more customers and orders',
        )
        parser.add_argument(
            '--no-oauth',
            action='store_true',
            help='Skip OAuth2 application creation',
        )
        parser.add_argument(
            '--no-superuser',
            action='store_true',
            help='Skip superuser creation',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🚀 Loading sample data for Customer Orders API...')
        )
        
        try:
            if options['clear']:
                self.clear_data()
            
            if options['fixtures_only']:
                self.load_fixtures()
            else:
                if not options['no_superuser']:
                    self.create_superuser()
                
                if not options['no_oauth']:
                    oauth_app = self.create_oauth_app()
                
                # Load from fixtures first
                self.load_fixtures()
                
                # Load extended data if requested
                if options['extended']:
                    self.load_extended_data()
            
            self.display_summary()
            self.display_next_steps()
            
        except Exception as e:
            raise CommandError(f'Error loading data: {str(e)}')

    def clear_data(self):
        """Clear existing data"""
        self.stdout.write("⚠️  Clearing existing data...")
        
        # Clear in proper order to avoid foreign key constraints
        Order.objects.all().delete()
        Customer.objects.all().delete()
        Application.objects.filter(name="Customer Orders API Client").delete()
        User.objects.filter(is_superuser=False).delete()
        
        self.stdout.write(
            self.style.SUCCESS("✅ Data cleared successfully")
        )

    def create_superuser(self):
        """Create superuser if not exists"""
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            self.stdout.write(
                self.style.SUCCESS("✅ Created superuser: admin/admin123")
            )
        else:
            self.stdout.write("ℹ️  Superuser already exists")

    def create_oauth_app(self):
        """Create OAuth2 application"""
        app_name = "Customer Orders API Client"
        
        if not Application.objects.filter(name=app_name).exists():
            app = Application.objects.create(
                name=app_name,
                client_type=Application.CLIENT_CONFIDENTIAL,
                authorization_grant_type=Application.GRANT_CLIENT_CREDENTIALS,
            )
            self.stdout.write(
                self.style.SUCCESS(f"✅ Created OAuth2 application: {app_name}")
            )
            self.stdout.write(f"   Client ID: {app.client_id}")
            self.stdout.write(f"   Client Secret: {app.client_secret}")
            
            # Display example curl command
            self.stdout.write("\n   Example token request:")
            self.stdout.write(f"   curl -X POST http://localhost:8000/o/token/ \\")
            self.stdout.write(f"     -H 'Content-Type: application/x-www-form-urlencoded' \\")
            self.stdout.write(f"     -d 'grant_type=client_credentials&client_id={app.client_id}&client_secret={app.client_secret}'")
            
            return app
        else:
            app = Application.objects.get(name=app_name)
            self.stdout.write("ℹ️  OAuth2 application already exists")
            return app

    def load_fixtures(self):
        """Load data from fixtures/sample_data.json"""
        fixtures_path = os.path.join('fixtures', 'sample_data.json')
        
        if os.path.exists(fixtures_path):
            self.stdout.write("📦 Loading data from fixtures...")
            try:
                call_command('loaddata', fixtures_path, verbosity=0)
                self.stdout.write(
                    self.style.SUCCESS("✅ Fixtures loaded successfully")
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"❌ Error loading fixtures: {str(e)}")
                )
        else:
            self.stdout.write(
                self.style.WARNING(f"⚠️  Fixtures file not found: {fixtures_path}")
            )

    def load_extended_data(self):
        """Load additional extended sample data"""
        self.stdout.write("📈 Loading extended sample data...")
        
        # Additional customers
        extended_customers = [
            {
                "name": "Michael Chen",
                "code": "CUST009",
                "phone_number": "+254700888999",
                "email": "michael.chen@example.com"
            },
            {
                "name": "Sarah Williams",
                "code": "CUST010",
                "phone_number": "+254700777666",
                "email": "sarah.williams@example.com"
            },
            {
                "name": "David Rodriguez",
                "code": "CUST011",
                "phone_number": "+254700555444",
                "email": "david.rodriguez@example.com"
            },
            {
                "name": "Emma Thompson",
                "code": "CUST012",
                "phone_number": "+254700333222",
                "email": "emma.thompson@example.com"
            },
            {
                "name": "James Anderson",
                "code": "CUST013",
                "phone_number": "+254700111000",
                "email": "james.anderson@example.com"
            }
        ]
        
        created_customers = []
        for customer_data in extended_customers:
            customer, created = Customer.objects.get_or_create(
                code=customer_data["code"],
                defaults=customer_data
            )
            if created:
                self.stdout.write(f"   ✅ Created customer: {customer.name} ({customer.code})")
                created_customers.append(customer)
            else:
                self.stdout.write(f"   ℹ️  Customer exists: {customer.name} ({customer.code})")
                created_customers.append(customer)
        
        # Additional orders for extended customers
        extended_orders = [
            {"customer_code": "CUST009", "item": "Gaming Laptop RTX 4080", "amount": "2299.00"},
            {"customer_code": "CUST009", "item": "Mechanical Gaming Keyboard", "amount": "179.00"},
            {"customer_code": "CUST010", "item": "MacBook Air M2", "amount": "1199.00"},
            {"customer_code": "CUST010", "item": "Magic Mouse", "amount": "79.00"},
            {"customer_code": "CUST011", "item": "Ultrawide Monitor 34-inch", "amount": "599.00"},
            {"customer_code": "CUST011", "item": "Webcam 4K", "amount": "199.00"},
            {"customer_code": "CUST012", "item": "iPad Pro 12.9-inch", "amount": "1099.00"},
            {"customer_code": "CUST012", "item": "Apple Pencil", "amount": "129.00"},
            {"customer_code": "CUST013", "item": "Surface Studio", "amount": "3499.00"},
            {"customer_code": "CUST013", "item": "Surface Dial", "amount": "99.00"},
        ]
        
        # Create customer mapping
        all_customers = Customer.objects.all()
        customer_map = {customer.code: customer for customer in all_customers}
        
        for order_data in extended_orders:
            customer = customer_map.get(order_data["customer_code"])
            if customer:
                order, created = Order.objects.get_or_create(
                    customer=customer,
                    item=order_data["item"],
                    defaults={"amount": Decimal(order_data["amount"])}
                )
                if created:
                    self.stdout.write(f"   ✅ Created order: {order.item} for {customer.name} - ${order.amount}")
        
        # Create some test orders with different dates for testing
        self.create_test_orders_with_dates(created_customers[:2])

    def create_test_orders_with_dates(self, customers):
        """Create test orders with specific dates for testing date filtering"""
        if not customers:
            return
            
        test_orders = [
            {
                "customer": customers[0],
                "item": "Test Order Today",
                "amount": "50.00",
                "days_ago": 0
            },
            {
                "customer": customers[0],
                "item": "Test Order Yesterday",
                "amount": "75.00",
                "days_ago": 1
            },
            {
                "customer": customers[1] if len(customers) > 1 else customers[0],
                "item": "Test Order Last Week",
                "amount": "100.00",
                "days_ago": 7
            },
            {
                "customer": customers[1] if len(customers) > 1 else customers[0],
                "item": "Test Order Last Month",
                "amount": "125.00",
                "days_ago": 30
            }
        ]
        
        for order_data in test_orders:
            order, created = Order.objects.get_or_create(
                customer=order_data["customer"],
                item=order_data["item"],
                defaults={"amount": Decimal(order_data["amount"])}
            )
            
            if created:
                # Set custom creation date
                order.created_at = datetime.now() - timedelta(days=order_data["days_ago"])
                order.time = order.created_at
                order.save()
                
                self.stdout.write(
                    f"   ✅ Created test order: {order.item} ({order_data['days_ago']} days ago)"
                )

    def display_summary(self):
        """Display summary of loaded data"""
        customer_count = Customer.objects.count()
        order_count = Order.objects.count()
        user_count = User.objects.count()
        app_count = Application.objects.count()
        
        self.stdout.write("\n" + "="*60)
        self.stdout.write(
            self.style.SUCCESS("📊 DATA LOADING SUMMARY")
        )
        self.stdout.write("="*60)
        self.stdout.write(f"👥 Total Customers: {customer_count}")
        self.stdout.write(f"📦 Total Orders: {order_count}")
        self.stdout.write(f"👤 Total Users: {user_count}")
        self.stdout.write(f"🔐 OAuth Applications: {app_count}")
        self.stdout.write("="*60)
        
        # Display recent orders
        recent_orders = Order.objects.select_related('customer').order_by('-created_at')[:5]
        if recent_orders:
            self.stdout.write("\n🕒 Recent Orders:")
            for order in recent_orders:
                self.stdout.write(
                    f"   • {order.item} - {order.customer.name} - ${order.amount}"
                )
        
        # Display top customers by order count
        from django.db.models import Count
        top_customers = Customer.objects.annotate(
            order_count=Count('orders')
        ).filter(order_count__gt=0).order_by('-order_count')[:3]
        
        if top_customers:
            self.stdout.write("\n🏆 Top Customers by Orders:")
            for customer in top_customers:
                self.stdout.write(
                    f"   • {customer.name} ({customer.code}) - {customer.order_count} orders"
                )

    def display_next_steps(self):
        """Display next steps for the user"""
        self.stdout.write("\n" + "="*60)
        self.stdout.write(
            self.style.SUCCESS("🚀 NEXT STEPS")
        )
        self.stdout.write("="*60)
        self.stdout.write("1. Start the development server:")
        self.stdout.write("   python manage.py runserver")
        self.stdout.write("\n2. Visit the admin panel:")
        self.stdout.write("   http://localhost:8000/admin/")
        self.stdout.write("   Username: admin | Password: admin123")
        self.stdout.write("\n3. Check the API documentation:")
        self.stdout.write("   http://localhost:8000/api/docs/")
        self.stdout.write("\n4. Test the health check:")
        self.stdout.write("   curl http://localhost:8000/api/v1/health/")
        self.stdout.write("\n5. Get OAuth2 token and test API:")
        self.stdout.write("   Use the Client ID and Secret displayed above")
        self.stdout.write("="*60)