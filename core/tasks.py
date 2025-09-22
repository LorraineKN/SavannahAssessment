from celery import shared_task
from django.conf import settings
import africastalking
import logging

logger = logging.getLogger(__name__)


@shared_task
def send_sms_notification(order_id):
    """Send SMS notification to customer when order is created"""
    try:
        from .models import Order
        
        order = Order.objects.get(id=order_id)
        customer = order.customer
        
        if not customer.phone_number:
            logger.warning(f"No phone number for customer {customer.code}")
            return False
        
        # Initialize Africa's Talking
        username = getattr(settings, 'AFRICASTALKING_USERNAME', 'sandbox')
        api_key = getattr(settings, 'AFRICASTALKING_API_KEY', '')
        
        if not api_key:
            logger.error("Africa's Talking API key not configured")
            return False
        
        africastalking.initialize(username, api_key)
        sms = africastalking.SMS
        
        # Compose message
        message = f"Hello {customer.name}, your order for {order.item} worth ${order.amount} has been received. Thank you!"
        
        # Send SMS
        response = sms.send(message, [customer.phone_number])
        
        logger.info(f"SMS sent to {customer.phone_number}: {response}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send SMS for order {order_id}: {str(e)}")
        return False