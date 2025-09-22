# API Documentation

## Base URL
```
https://api.your-domain.com/api/v1/
```

## Authentication

The API uses OAuth2 with Bearer tokens for authentication. All endpoints require authentication unless otherwise specified.

### Getting an Access Token

#### Client Credentials Flow (Recommended for server-to-server)

```bash
curl -X POST https://api.your-domain.com/o/token/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=YOUR_CLIENT_ID&client_secret=YOUR_CLIENT_SECRET"
```

**Response:**
```json
{
  "access_token": "your-access-token",
  "expires_in": 3600,
  "token_type": "Bearer",
  "scope": "read write"
}
```

### Using the Access Token

Include the token in the Authorization header:
```bash
curl -H "Authorization: Bearer your-access-token" \
  https://api.your-domain.com/api/v1/customers/
```

## Error Handling

### Standard HTTP Status Codes

| Code | Description |
|------|-------------|
| 200 | OK - Request successful |
| 201 | Created - Resource created successfully |
| 400 | Bad Request - Invalid request data |
| 401 | Unauthorized - Authentication required |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource not found |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error - Server error |

### Error Response Format

```json
{
  "error": "error_code",
  "message": "Human readable error message",
  "details": {
    "field_name": ["Field specific error messages"]
  }
}
```

## Rate Limiting

- **Rate Limit**: 1000 requests per hour per client
- **Headers**: Rate limit information is included in response headers
  - `X-RateLimit-Limit`: Request limit per hour
  - `X-RateLimit-Remaining`: Remaining requests in current window
  - `X-RateLimit-Reset`: Time when rate limit resets (Unix timestamp)

## Pagination

List endpoints support pagination with the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `page` | Page number | 1 |
| `page_size` | Items per page (max 100) | 20 |

**Response Format:**
```json
{
  "count": 150,
  "next": "https://api.your-domain.com/api/v1/customers/?page=2",
  "previous": null,
  "results": [...]
}
```

## Customers API

### List Customers

**Endpoint:** `GET /api/v1/customers/`

**Description:** Retrieve a paginated list of all customers.

**Query Parameters:**
- `page` (integer): Page number
- `page_size` (integer): Items per page (max 100)
- `search` (string): Search by name or code
- `ordering` (string): Sort by field (prefix with `-` for descending)

**Example Request:**
```bash
curl -H "Authorization: Bearer your-token" \
  "https://api.your-domain.com/api/v1/customers/?page=1&page_size=10&search=john&ordering=-created_at"
```

**Example Response:**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "name": "John Doe",
      "code": "CUST001",
      "phone_number": "+254700123456",
      "email": "john@example.com",
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### Create Customer

**Endpoint:** `POST /api/v1/customers/`

**Description:** Create a new customer.

**Request Body:**
```json
{
  "name": "Jane Smith",
  "code": "CUST002",
  "phone_number": "+254700987654",
  "email": "jane@example.com"
}
```

**Field Validation:**
- `name` (required): Customer name (max 255 characters)
- `code` (required): Unique customer code (max 50 characters)
- `phone_number` (optional): Valid phone number format
- `email` (optional): Valid email address

**Example Request:**
```bash
curl -X POST \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "code": "CUST002",
    "phone_number": "+254700987654",
    "email": "jane@example.com"
  }' \
  https://api.your-domain.com/api/v1/customers/
```

**Example Response:**
```json
{
  "id": "456e7890-e89b-12d3-a456-426614174001",
  "name": "Jane Smith",
  "code": "CUST002",
  "phone_number": "+254700987654",
  "email": "jane@example.com",
  "created_at": "2024-01-15T11:00:00Z",
  "updated_at": "2024-01-15T11:00:00Z"
}
```

### Get Customer

**Endpoint:** `GET /api/v1/customers/{id}/`

**Description:** Retrieve a specific customer by ID.

**Path Parameters:**
- `id` (UUID): Customer ID

**Example Request:**
```bash
curl -H "Authorization: Bearer your-token" \
  https://api.your-domain.com/api/v1/customers/123e4567-e89b-12d3-a456-426614174000/
```

**Example Response:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "name": "John Doe",
  "code": "CUST001",
  "phone_number": "+254700123456",
  "email": "john@example.com",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

### Update Customer

**Endpoint:** `PUT /api/v1/customers/{id}/`

**Description:** Update a customer (full update).

**Path Parameters:**
- `id` (UUID): Customer ID

**Request Body:**
```json
{
  "name": "John Doe Updated",
  "code": "CUST001",
  "phone_number": "+254700123456",
  "email": "john.updated@example.com"
}
```

**Example Request:**
```bash
curl -X PUT \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe Updated",
    "code": "CUST001",
    "phone_number": "+254700123456",
    "email": "john.updated@example.com"
  }' \
  https://api.your-domain.com/api/v1/customers/123e4567-e89b-12d3-a456-426614174000/
```

### Partial Update Customer

**Endpoint:** `PATCH /api/v1/customers/{id}/`

**Description:** Partially update a customer.

**Request Body:**
```json
{
  "email": "john.new@example.com"
}
```

### Delete Customer

**Endpoint:** `DELETE /api/v1/customers/{id}/`

**Description:** Delete a customer and all associated orders.

**Example Request:**
```bash
curl -X DELETE \
  -H "Authorization: Bearer your-token" \
  https://api.your-domain.com/api/v1/customers/123e4567-e89b-12d3-a456-426614174000/
```

**Response:** `204 No Content`

### Get Customer Orders

**Endpoint:** `GET /api/v1/customers/{customer_id}/orders/`

**Description:** Retrieve all orders for a specific customer.

**Path Parameters:**
- `customer_id` (UUID): Customer ID

**Example Request:**
```bash
curl -H "Authorization: Bearer your-token" \
  https://api.your-domain.com/api/v1/customers/123e4567-e89b-12d3-a456-426614174000/orders/
```

## Orders API

### List Orders

**Endpoint:** `GET /api/v1/orders/`

**Description:** Retrieve a paginated list of all orders.

**Query Parameters:**
- `page` (integer): Page number
- `page_size` (integer): Items per page (max 100)
- `customer` (UUID): Filter by customer ID
- `item` (string): Filter by item name
- `min_amount` (decimal): Minimum order amount
- `max_amount` (decimal): Maximum order amount
- `ordering` (string): Sort by field

**Example Request:**
```bash
curl -H "Authorization: Bearer your-token" \
  "https://api.your-domain.com/api/v1/orders/?customer=123e4567-e89b-12d3-a456-426614174000&min_amount=100"
```

**Example Response:**
```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "789e0123-e89b-12d3-a456-426614174002",
      "customer": "123e4567-e89b-12d3-a456-426614174000",
      "customer_name": "John Doe",
      "customer_code": "CUST001",
      "item": "Laptop",
      "amount": "1500.00",
      "time": "2024-01-15T12:00:00Z",
      "created_at": "2024-01-15T12:00:00Z",
      "updated_at": "2024-01-15T12:00:00Z"
    }
  ]
}
```

### Create Order

**Endpoint:** `POST /api/v1/orders/`

**Description:** Create a new order. This will automatically trigger an SMS notification to the customer if they have a phone number.

**Request Body:**
```json
{
  "customer_code": "CUST001",
  "item": "Smartphone",
  "amount": "800.00"
}
```

**Field Validation:**
- `customer_code` (required): Must match an existing customer code
- `item` (required): Item description (max 255 characters)
- `amount` (required): Positive decimal value

**Example Request:**
```bash
curl -X POST \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_code": "CUST001",
    "item": "Smartphone",
    "amount": "800.00"
  }' \
  https://api.your-domain.com/api/v1/orders/
```

**Example Response:**
```json
{
  "id": "abc1234d-e89b-12d3-a456-426614174003",
  "customer": "123e4567-e89b-12d3-a456-426614174000",
  "customer_name": "John Doe",
  "customer_code": "CUST001",
  "item": "Smartphone",
  "amount": "800.00",
  "time": "2024-01-15T13:00:00Z",
  "created_at": "2024-01-15T13:00:00Z",
  "updated_at": "2024-01-15T13:00:00Z"
}
```

**SMS Notification:**
When an order is created, the customer will receive an SMS like:
```
Hello John Doe, your order for Smartphone worth $800.00 has been received. Thank you!
```

### Get Order

**Endpoint:** `GET /api/v1/orders/{id}/`

**Description:** Retrieve a specific order by ID.

**Path Parameters:**
- `id` (UUID): Order ID

**Example Request:**
```bash
curl -H "Authorization: Bearer your-token" \
  https://api.your-domain.com/api/v1/orders/789e0123-e89b-12d3-a456-426614174002/
```

### Update Order

**Endpoint:** `PUT /api/v1/orders/{id}/`

**Description:** Update an order (full update).

**Request Body:**
```json
{
  "customer": "123e4567-e89b-12d3-a456-426614174000",
  "item": "Updated Item",
  "amount": "1200.00"
}
```

### Delete Order

**Endpoint:** `DELETE /api/v1/orders/{id}/`

**Description:** Delete an order.

**Example Request:**
```bash
curl -X DELETE \
  -H "Authorization: Bearer your-token" \
  https://api.your-domain.com/api/v1/orders/789e0123-e89b-12d3-a456-426614174002/
```

## OAuth2 Endpoints

### Token Endpoint

**Endpoint:** `POST /o/token/`

**Description:** Obtain access tokens.

#### Client Credentials Grant
```bash
curl -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=CLIENT_ID&client_secret=CLIENT_SECRET" \
  https://api.your-domain.com/o/token/
```

#### Refresh Token Grant
```bash
curl -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=refresh_token&refresh_token=REFRESH_TOKEN&client_id=CLIENT_ID&client_secret=CLIENT_SECRET" \
  https://api.your-domain.com/o/token/
```

### Revoke Token

**Endpoint:** `POST /o/revoke_token/`

**Description:** Revoke an access or refresh token.

```bash
curl -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "token=ACCESS_TOKEN&client_id=CLIENT_ID&client_secret=CLIENT_SECRET" \
  https://api.your-domain.com/o/revoke_token/
```

## API Schema

### OpenAPI Schema

**Endpoint:** `GET /api/schema/`

**Description:** Get the OpenAPI 3.0 schema for the API.

### Interactive Documentation

**Endpoint:** `GET /api/docs/`

**Description:** Access the Swagger UI for interactive API documentation.

## Webhooks (Future Feature)

### Order Created Webhook

When an order is created, a webhook can be sent to your configured endpoint:

**Payload:**
```json
{
  "event": "order.created",
  "timestamp": "2024-01-15T13:00:00Z",
  "data": {
    "order": {
      "id": "abc1234d-e89b-12d3-a456-426614174003",
      "customer_code": "CUST001",
      "item": "Smartphone",
      "amount": "800.00",
      "time": "2024-01-15T13:00:00Z"
    }
  }
}
```

## SDK Examples

### Python SDK Example

```python
import requests

class CustomerOrdersAPI:
    def __init__(self, base_url, client_id, client_secret):
        self.base_url = base_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        
    def authenticate(self):
        """Get access token"""
        response = requests.post(f"{self.base_url}/o/token/", data={
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret
        })
        response.raise_for_status()
        self.access_token = response.json()['access_token']
        
    def _headers(self):
        return {'Authorization': f'Bearer {self.access_token}'}
        
    def create_customer(self, name, code, phone_number=None, email=None):
        """Create a new customer"""
        data = {'name': name, 'code': code}
        if phone_number:
            data['phone_number'] = phone_number
        if email:
            data['email'] = email
            
        response = requests.post(
            f"{self.base_url}/api/v1/customers/",
            json=data,
            headers=self._headers()
        )
        response.raise_for_status()
        return response.json()
        
    def create_order(self, customer_code, item, amount):
        """Create a new order"""
        response = requests.post(
            f"{self.base_url}/api/v1/orders/",
            json={
                'customer_code': customer_code,
                'item': item,
                'amount': str(amount)
            },
            headers=self._headers()
        )
        response.raise_for_status()
        return response.json()

# Usage
api = CustomerOrdersAPI(
    'https://api.your-domain.com',
    'your-client-id',
    'your-client-secret'
)
api.authenticate()

# Create customer
customer = api.create_customer(
    name='John Doe',
    code='CUST001',
    phone_number='+254700123456',
    email='john@example.com'
)

# Create order
order = api.create_order(
    customer_code='CUST001',
    item='Laptop',
    amount=1500.00
)
```

### JavaScript SDK Example

```javascript
class CustomerOrdersAPI {
    constructor(baseUrl, clientId, clientSecret) {
        this.baseUrl = baseUrl;
        this.clientId = clientId;
        this.clientSecret = clientSecret;
        this.accessToken = null;
    }
    
    async authenticate() {
        const response = await fetch(`${this.baseUrl}/o/token/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                grant_type: 'client_credentials',
                client_id: this.clientId,
                client_secret: this.clientSecret
            })
        });
        
        const data = await response.json();
        this.accessToken = data.access_token;
    }
    
    async createCustomer(customerData) {
        const response = await fetch(`${this.baseUrl}/api/v1/customers/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.accessToken}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(customerData)
        });
        
        return await response.json();
    }
    
    async createOrder(orderData) {
        const response = await fetch(`${this.baseUrl}/api/v1/orders/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.accessToken}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(orderData)
        });
        
        return await response.json();
    }
}

// Usage
const api = new CustomerOrdersAPI(
    'https://api.your-domain.com',
    'your-client-id',
    'your-client-secret'
);

await api.authenticate();

const customer = await api.createCustomer({
    name: 'Jane Smith',
    code: 'CUST002',
    phone_number: '+254700987654',
    email: 'jane@example.com'
});

const order = await api.createOrder({
    customer_code: 'CUST002',
    item: 'Smartphone',
    amount: '800.00'
});
```

## Testing the API

### Using curl

```bash
# Set variables
BASE_URL="https://api.your-domain.com"
CLIENT_ID="your-client-id"
CLIENT_SECRET="your-client-secret"

# Get token
TOKEN=$(curl -s -X POST "$BASE_URL/o/token/" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=$CLIENT_ID&client_secret=$CLIENT_SECRET" \
  | jq -r '.access_token')

# Create customer
curl -X POST "$BASE_URL/api/v1/customers/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Customer",
    "code": "TEST001",
    "phone_number": "+254700000000",
    "email": "test@example.com"
  }'

# Create order
curl -X POST "$BASE_URL/api/v1/orders/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_code": "TEST001",
    "item": "Test Item",
    "amount": "100.00"
  }'
```

### Using Postman

1. Import the OpenAPI schema from `/api/schema/`
2. Set up environment variables for base URL and credentials
3. Use the pre-request script to automatically get tokens
4. Test all endpoints with various scenarios

This API documentation provides comprehensive information for integrating with the Customer Orders API, including authentication, all available endpoints, error handling, and practical examples in multiple programming languages.