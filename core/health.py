from django.http import JsonResponse
from django.db import connection
from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiExample
from drf_spectacular.openapi import AutoSchema
from rest_framework.decorators import api_view
import redis
import logging

logger = logging.getLogger(__name__)


@extend_schema(
    summary="Health check",
    description="Check the health status of the API and its dependencies (database, Redis).",
    tags=['Health'],
    responses={
        200: {
            'type': 'object',
            'properties': {
                'status': {'type': 'string', 'example': 'healthy'},
                'checks': {
                    'type': 'object',
                    'properties': {
                        'database': {'type': 'boolean'},
                        'redis': {'type': 'boolean'}
                    }
                },
                'version': {'type': 'string', 'example': '1.0.0'}
            }
        },
        503: {
            'type': 'object',
            'properties': {
                'status': {'type': 'string', 'example': 'unhealthy'},
                'checks': {
                    'type': 'object',
                    'properties': {
                        'database': {'type': 'boolean'},
                        'redis': {'type': 'boolean'}
                    }
                },
                'version': {'type': 'string', 'example': '1.0.0'}
            }
        }
    },
    examples=[
        OpenApiExample(
            "Healthy Response",
            value={
                "status": "healthy",
                "checks": {
                    "database": True,
                    "redis": True
                },
                "version": "1.0.0"
            }
        ),
        OpenApiExample(
            "Unhealthy Response",
            value={
                "status": "unhealthy",
                "checks": {
                    "database": False,
                    "redis": True
                },
                "version": "1.0.0"
            }
        )
    ]
)
@api_view(['GET'])
def health_check(request):
    """
    Health check endpoint for monitoring.
    
    Returns the health status of the API and its dependencies.
    Used by load balancers and monitoring systems.
    """
    health_status = {
        'status': 'healthy',
        'checks': {
            'database': False,
            'redis': False,
        },
        'version': '1.0.0'
    }
    
    # Check database connection
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        health_status['checks']['database'] = True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        health_status['status'] = 'unhealthy'
    
    # Check Redis connection
    try:
        redis_client = redis.from_url(settings.CELERY_BROKER_URL)
        redis_client.ping()
        health_status['checks']['redis'] = True
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        health_status['status'] = 'unhealthy'
    
    status_code = 200 if health_status['status'] == 'healthy' else 503
    return JsonResponse(health_status, status=status_code)