# API Documentation

This project uses **drf-spectacular** to automatically generate comprehensive OpenAPI 3.0 documentation for all API endpoints.

## Accessing the Documentation

### Swagger UI (Interactive)
Visit: `http://localhost:8000/api/docs/`

The Swagger UI provides an interactive interface where you can:
- Browse all available endpoints
- View request/response schemas
- Test API calls directly from the browser
- See example requests and responses
- Understand authentication requirements

### OpenAPI Schema (JSON)
Visit: `http://localhost:8000/api/schema/`

This endpoint returns the raw OpenAPI 3.0 schema in JSON format, which can be used with:
- API testing tools (Postman, Insomnia)
- Code generation tools
- Third-party documentation generators

## Documentation Features

### Comprehensive Endpoint Coverage
- **Customers**: Full CRUD operations with validation examples
- **Orders**: Creation with customer code lookup, full management
- **Health Check**: System status monitoring

### Rich Schema Information
- Detailed request/response examples
- Field validation rules and constraints
- Error response formats
- Authentication requirements per endpoint

### OAuth2 Integration
- Scope-based access control documentation
- Token requirements clearly specified
- Authentication flow examples

### Organized by Tags
- **Customers**: Customer management operations
- **Orders**: Order management operations  
- **Health**: System monitoring endpoints

## Testing the Documentation

Run the test script to verify all documentation endpoints are working:

```bash
python test_docs.py
```

## Authentication in Documentation

The API uses OAuth2 with the following scopes:
- `read`: Required for GET operations
- `write`: Required for POST, PUT, PATCH, DELETE operations

To test authenticated endpoints in Swagger UI:
1. Create an OAuth2 application using: `python manage.py create_oauth_app`
2. Obtain an access token
3. Click "Authorize" in Swagger UI and enter your token

## Customization

The documentation is configured in `config/settings.py` under `SPECTACULAR_SETTINGS`. You can customize:
- API title and description
- Version information
- Server URLs
- Contact information
- External documentation links
- Tags and organization

## Examples

### Customer Creation
```json
{
  "name": "John Doe",
  "code": "CUST001", 
  "phone_number": "+254700000000",
  "email": "john@example.com"
}
```

### Order Creation
```json
{
  "customer_code": "CUST001",
  "item": "Product A",
  "amount": "99.99"
}
```

### Health Check Response
```json
{
  "status": "healthy",
  "checks": {
    "database": true,
    "redis": true
  },
  "version": "1.0.0"
}
```

## Integration with Development Workflow

The documentation is automatically updated when you:
- Add new endpoints
- Modify serializers
- Update view docstrings
- Change validation rules

No manual documentation updates required - everything stays in sync with your code!