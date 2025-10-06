# Digital Identification API - API Documentation

## Overview

This document provides detailed API documentation for the Digital Identification System. The system provides RESTful APIs for user management, authentication, and credential operations. It integrates with an external blockchain service running on `http://127.0.0.1:5003` for DID registration.

**Base URLs**:
- Main Application: `http://127.0.0.1:5000`
- Admin Portal: `http://127.0.0.1:5001`

## Table of Contents

- [Authentication](#authentication)
- [User Management](#user-management)
- [Credentials](#credentials)
- [Admin Operations](#admin-operations)
- [External Blockchain Integration](#external-blockchain-integration)
- [Error Handling](#error-handling)

## Authentication

All authenticated endpoints require a valid session cookie. Our system uses Flask sessions for authentication - simple and effective.

### Login

**Endpoint**: `POST /api/auth/login`

**Description**: Authenticates a user and creates a session.

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
    "email": "user@example.com",
    "password": "SecurePassword123!"
}
```

**Success Response** (200 OK):
```json
{
    "success": true,
    "message": "Login successful",
    "user_id": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "role": "citizen"
}
```

**Error Response** (401 Unauthorized):
```json
{
    "success": false,
    "message": "Invalid credentials"
}
```

### Logout

**Endpoint**: `POST /api/auth/logout`

**Description**: Ends the user session.

**Success Response** (200 OK):
```json
{
    "success": true,
    "message": "Logged out successfully"
}
```

### Register

**Endpoint**: `POST /api/auth/register`

**Description**: Registers a new user. This endpoint automatically calls the external blockchain service to register a DID and obtain OpenID4VC credentials. If the external service is unavailable, the user is still created but without blockchain fields.

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
    "first_name": "John",
    "middle_name": "Michael",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "password": "SecurePassword123!",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-15",
    "address": "123 Main Street",
    "street": "Main Street",
    "city": "Toronto",
    "province": "Ontario"
}
```

**Field Requirements**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `first_name` | string | Yes | User's first name |
| `middle_name` | string | No | User's middle name |
| `last_name` | string | Yes | User's last name |
| `email` | string | Yes | Valid email address (must be unique) |
| `password` | string | Yes | Min 8 characters |
| `phone` | string | No | Phone number |
| `date_of_birth` | string | No | Format: YYYY-MM-DD |
| `address` | string | No | Full address |
| `street` | string | No | Street name |
| `city` | string | No | City name |
| `province` | string | No | Province/state |

**Success Response** (201 Created):
```json
{
    "success": true,
    "message": "User registered successfully",
    "user_id": "507f1f77bcf86cd799439011",
    "digital_id": "DID-123-45-6789",
    "did_registration": "did:example:123456789abcdefghi",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz789",
    "email": "john.doe@example.com"
}
```

**Note**: If the external blockchain service is unavailable, `did_registration` and `open_id_4_vc` will be `null` in the response.

**Error Responses**:

400 Bad Request (Email already exists):
```json
{
    "success": false,
    "message": "Email already registered",
    "error_code": "EMAIL_EXISTS"
}
```

400 Bad Request (Missing required fields):
```json
{
    "success": false,
    "message": "Missing required fields: first_name, last_name, email",
    "error_code": "MISSING_FIELDS"
}
```

500 Internal Server Error (Database error):
```json
{
    "success": false,
    "message": "Registration failed due to server error",
    "error_code": "SERVER_ERROR"
}
```

## User Management

### Get Current User Profile

**Endpoint**: `GET /api/users/profile`

**Description**: Returns the authenticated user's profile information.

**Authentication**: Required (session cookie)

**Success Response** (200 OK):
```json
{
    "user_id": "507f1f77bcf86cd799439011",
    "email": "john.doe@example.com",
    "first_name": "John",
    "middle_name": "Michael",
    "last_name": "Doe",
    "digital_id": "DID-123-45-6789",
    "did_registration": "did:example:123456789abcdefghi",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz789",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-15",
    "address": "123 Main Street",
    "street": "Main Street",
    "city": "Toronto",
    "province": "Ontario",
    "role": "citizen",
    "created_at": "2025-01-15T10:30:00Z",
    "updated_at": "2025-01-15T10:30:00Z"
}
```

**Error Response** (401 Unauthorized):
```json
{
    "success": false,
    "message": "Authentication required"
}
```

### Update User Profile

**Endpoint**: `PUT /api/users/profile`

**Description**: Updates the authenticated user's profile information.

**Authentication**: Required

**Request Body** (all fields optional):
```json
{
    "first_name": "John",
    "middle_name": "Michael",
    "last_name": "Doe",
    "phone": "+1234567890",
    "address": "456 New Street",
    "street": "New Street",
    "city": "Toronto",
    "province": "Ontario"
}
```

**Note**: Email, password, `digital_id`, `did_registration`, and `open_id_4_vc` cannot be updated through this endpoint (for security reasons).

**Success Response** (200 OK):
```json
{
    "success": true,
    "message": "Profile updated successfully",
    "user": {
        "user_id": "507f1f77bcf86cd799439011",
        "email": "john.doe@example.com",
        "first_name": "John",
        "middle_name": "Michael",
        "last_name": "Doe",
        "phone": "+1234567890",
        "address": "456 New Street"
    }
}
```

## Credentials

**Note**: Credential issuance and verification are now handled by the external blockchain service. The endpoints below are legacy and may require updates to integrate with the external service.

### Get User Credentials

**Endpoint**: `GET /api/credentials`

**Description**: Returns all credentials associated with the authenticated user.

**Authentication**: Required

**Success Response** (200 OK):
```json
{
    "credentials": [
        {
            "credential_id": "cred_123456",
            "type": "identity_credential",
            "issuer": "Government of Canada",
            "issued_date": "2025-01-15",
            "status": "active",
            "did": "did:example:123456789abcdefghi"
        }
    ]
}
```

## Admin Operations

### Admin Login

**Endpoint**: `POST /api/admin/login`

**Description**: Authenticates an admin user.

**Request Body**:
```json
{
    "email": "admin@digitalid.gov",
    "password": "AdminPassword123!"
}
```

**Success Response** (200 OK):
```json
{
    "success": true,
    "message": "Admin login successful",
    "user_id": "507f1f77bcf86cd799439012",
    "role": "admin"
}
```

### Create User (Admin)

**Endpoint**: `POST /api/admin/users`

**Description**: Admin endpoint to create a new user with blockchain registration.

**Authentication**: Required (admin role)

**Request Body**:
```json
{
    "first_name": "Jane",
    "middle_name": "Marie",
    "last_name": "Smith",
    "email": "jane.smith@example.com",
    "password": "SecurePassword123!",
    "phone": "+1234567890",
    "date_of_birth": "1985-05-20",
    "address": "789 Admin Street",
    "street": "Admin Street",
    "city": "Ottawa",
    "province": "Ontario",
    "role": "citizen"
}
```

**Success Response** (201 Created):
```json
{
    "success": true,
    "message": "User created successfully",
    "user_id": "507f1f77bcf86cd799439013",
    "digital_id": "DID-987-65-4321",
    "did_registration": "did:example:987654321zyxwvutsr",
    "open_id_4_vc": "https://issuer.example.com/credentials/abc123"
}
```

### List All Users (Admin)

**Endpoint**: `GET /api/admin/users`

**Description**: Returns a list of all users in the system.

**Authentication**: Required (admin role)

**Query Parameters**:
- `page` (optional): Page number (default: 1)
- `limit` (optional): Results per page (default: 50)
- `role` (optional): Filter by role (citizen, issuer, verifier, admin)

**Success Response** (200 OK):
```json
{
    "users": [
        {
            "user_id": "507f1f77bcf86cd799439011",
            "email": "john.doe@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "digital_id": "DID-123-45-6789",
            "role": "citizen",
            "created_at": "2025-01-15T10:30:00Z"
        }
    ],
    "total": 100,
    "page": 1,
    "pages": 2
}
```

## External Blockchain Integration

Our system integrates with an external blockchain service for DID operations. This service must be running on `http://127.0.0.1:5003`.

### What We Send to the External Service

During user registration, we send this data to `POST http://127.0.0.1:5003/api/v1/did/register`:

```json
{
    "first_name": "John",
    "middle_name": "Michael",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "address": {
        "address": "123 Main Street",
        "street": "Main Street",
        "city": "Toronto",
        "province": "Ontario"
    }
}
```

### What the External Service Returns

**Success Response** (200 OK):
```json
{
    "success": true,
    "message": "DID registration successful",
    "did_registration": "did:example:123456789abcdefghi",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz789",
    "transaction_id": "blockchain-tx-id-optional"
}
```

**Failure Response** (400/500):
```json
{
    "success": false,
    "message": "Detailed error message",
    "error_code": "OPTIONAL_ERROR_CODE"
}
```

### External API Endpoints (Reference)

These endpoints should be implemented by the external blockchain service:

#### Health Check
**Endpoint**: `GET http://127.0.0.1:5003/api/v1/health`

**Expected Response**:
```json
{
    "status": "healthy"
}
```

#### DID Registration
**Endpoint**: `POST http://127.0.0.1:5003/api/v1/did/register`

See "What We Send" section above for request format.

#### DID Verification (Future)
**Endpoint**: `POST http://127.0.0.1:5003/api/v1/did/verify`

**Request**:
```json
{
    "did": "did:example:123456789abcdefghi"
}
```

**Response**:
```json
{
    "valid": true,
    "details": {
        "did": "did:example:123456789abcdefghi",
        "status": "active",
        "created_at": "2025-01-15T10:30:00Z"
    }
}
```

## Error Handling

### Standard Error Response Format

All error responses follow this format:

```json
{
    "success": false,
    "message": "Human-readable error description",
    "error_code": "MACHINE_READABLE_CODE",
    "details": {}
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `AUTH_REQUIRED` | 401 | Authentication required |
| `INVALID_CREDENTIALS` | 401 | Invalid email or password |
| `EMAIL_EXISTS` | 400 | Email already registered |
| `MISSING_FIELDS` | 400 | Required fields missing |
| `INVALID_INPUT` | 400 | Input validation failed |
| `NOT_FOUND` | 404 | Resource not found |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `SERVER_ERROR` | 500 | Internal server error |
| `BLOCKCHAIN_ERROR` | 503 | External blockchain service unavailable |

### External Service Errors

When the external blockchain service is unavailable or returns an error:

```json
{
    "success": true,
    "message": "User registered successfully (blockchain registration pending)",
    "user_id": "507f1f77bcf86cd799439011",
    "digital_id": "DID-123-45-6789",
    "did_registration": null,
    "open_id_4_vc": null,
    "warning": "External blockchain service unavailable. DID registration will be retried."
}
```

**Note**: User registration succeeds even if blockchain registration fails. This is by design - graceful degradation.

## Rate Limiting

Currently, there are no rate limits enforced. For production deployment, consider implementing:
- Per-IP rate limiting
- Per-user rate limiting for authenticated endpoints
- Exponential backoff for repeated failed authentication attempts

## API Versioning

Current API version: `v1`

All endpoints are currently unversioned. Future versions may use `/api/v2/` prefix.

## Testing the API

### Using cURL

#### Register a user:
```bash
curl -X POST http://127.0.0.1:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Test",
    "last_name": "User",
    "email": "test@example.com",
    "password": "TestPassword123!",
    "phone": "+1234567890"
  }'
```

#### Login:
```bash
curl -X POST http://127.0.0.1:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "email": "test@example.com",
    "password": "TestPassword123!"
  }'
```

#### Get profile (using session cookie):
```bash
curl -X GET http://127.0.0.1:5000/api/users/profile \
  -b cookies.txt
```

### Using Postman

1. Import the endpoints into Postman
2. Use Postman's cookie management for session handling
3. Set `Content-Type: application/json` header for POST/PUT requests

### Using Python requests

```python
import requests

BASE_URL = "http://127.0.0.1:5000"

# Create a session to persist cookies
session = requests.Session()

# Register
response = session.post(f"{BASE_URL}/api/auth/register", json={
    "first_name": "Test",
    "last_name": "User",
    "email": "test@example.com",
    "password": "TestPassword123!"
})
print(response.json())

# Login
response = session.post(f"{BASE_URL}/api/auth/login", json={
    "email": "test@example.com",
    "password": "TestPassword123!"
})
print(response.json())

# Get profile (session cookie automatically sent)
response = session.get(f"{BASE_URL}/api/users/profile")
print(response.json())
```

## Support

For issues related to:
- **API functionality**: Check application logs
- **External blockchain integration**: Verify external service is running on port 5003
- **Authentication issues**: Clear cookies and try again

## Changelog

### Version 2.0 (October 2025)
- Removed internal blockchain implementation
- Integrated with external blockchain service
- Added Digital ID generation (SSN-like format)
- Updated all endpoints to support new blockchain fields
- Added graceful degradation for external service failures

### Version 1.0 (Initial Release)
- Basic user management
- Internal Algorand blockchain integration
- Credential issuance and verification

---

**Last Updated**: October 2025