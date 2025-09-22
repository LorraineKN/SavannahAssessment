#!/usr/bin/env python
"""
Simple script to test the API documentation endpoints.
Run this after starting the Django server to verify the docs are working.
"""

import requests
import json

def test_api_docs():
    """Test that the API documentation endpoints are accessible"""
    base_url = "http://localhost:8000"
    
    endpoints_to_test = [
        "/api/schema/",
        "/api/docs/",
        "/api/v1/health/"
    ]
    
    print("Testing API documentation endpoints...")
    print("=" * 50)
    
    for endpoint in endpoints_to_test:
        url = f"{base_url}{endpoint}"
        try:
            response = requests.get(url, timeout=5)
            status = "✅ OK" if response.status_code == 200 else f"❌ {response.status_code}"
            print(f"{endpoint:<20} {status}")
            
            if endpoint == "/api/v1/health/":
                try:
                    health_data = response.json()
                    print(f"  Health Status: {health_data.get('status', 'unknown')}")
                except:
                    pass
                    
        except requests.exceptions.RequestException as e:
            print(f"{endpoint:<20} ❌ Connection Error: {e}")
    
    print("\n" + "=" * 50)
    print("Documentation URLs:")
    print(f"📖 Swagger UI: {base_url}/api/docs/")
    print(f"📋 OpenAPI Schema: {base_url}/api/schema/")
    print(f"❤️  Health Check: {base_url}/api/v1/health/")

if __name__ == "__main__":
    test_api_docs()