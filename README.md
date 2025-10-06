# Digital Identification API

## Overview

This is a Flask-based Digital Identification API system that manages citizen registration and verification. The system integrates with an **external blockchain service** for DID (Decentralized Identifier) registration because, apparently, we can't just store everything in MongoDB like normal people.

## Table of Contents

- [System Architecture](#system-architecture)
- [External Blockchain Integration](#external-blockchain-integration)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Testing External API Integration](#testing-external-api-integration)
- [Troubleshooting](#troubleshooting)

## System Architecture

### Core Components

1. **Flask Application** (`app.py`, `admin_app.py`)
   - Main web server handling HTTP requests
   - Dual portal system (user and admin)
   - Session management and authentication

2. **MongoDB Database**
   - Stores user profiles, credentials, audit logs
   - Collections: `users`, `credentials`, `audit_logs`, `government_entities`

3. **External Blockchain Service** (The reason you're reading this)
   - Separate service running on `http://127.0.0.1:5003`
   - Handles DID registration and OpenID4VC issuance
   - Expected to be running before user registration attempts

### Data Flow

```
User Registration Request
    ↓
Flask API receives data
    ↓
Generate Digital ID (DID-XXX-XX-XXXX format)
    ↓
Call External Blockchain API at 127.0.0.1:5003
    ↓
External API returns Did_registration & Open_id_4_vc
    ↓
Save everything to MongoDB
    ↓
Return success response to user
```

If the external API decides to be unresponsive (which it will, at some point), the system gracefully handles the failure and still creates the user record - just without the blockchain fields populated.

## External Blockchain Integration

### The Integration Nobody Asked For (But Here We Are)

The external blockchain service is a **separate application** that must be running on `127.0.0.1:5003`. This API handles all the blockchain magic so we don't have to deal with it directly in this codebase.

### Configuration

External API settings are configured in `app/external_api_config.py`:

```python
EXTERNAL_BLOCKCHAIN_CONFIG = {
    'base_url': 'http://127.0.0.1:5003',
    'endpoints': {
        'register_did': '/api/v1/did/register',
        'verify_did': '/api/v1/did/verify',
        'health_check': '/api/v1/health',
    },
    'timeout': 30,  # Because 30 seconds isn't long enough to get coffee
    'max_retries': 3,  # Third time's the charm, right?
    'retry_delay': 2,  # 2 seconds between retries
}
```

**IMPORTANT**: Make sure the external blockchain service is actually running before you try to register users, or you'll just get a bunch of timeout errors in your logs.

### What We Send to the External API

When a user registers, we send the following data to `POST http://127.0.0.1:5003/api/v1/did/register`:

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

**Request Headers:**
```
Content-Type: application/json
```

### What the External API Better Send Back

The external blockchain API **must** return this exact structure (or we'll have problems):

#### Success Response (Status 200):
```json
{
    "success": true,
    "message": "DID registration successful",
    "did_registration": "did:example:123456789abcdefghi",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz789",
    "transaction_id": "optional-blockchain-tx-id"
}
```

#### Failure Response (Status 400/500):
```json
{
    "success": false,
    "message": "Detailed error message explaining what went wrong",
    "error_code": "OPTIONAL_ERROR_CODE"
}
```

### Required Fields in Success Response

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `success` | boolean | **YES** | Must be `true` for successful registration |
| `message` | string | **YES** | Human-readable status message |
| `did_registration` | string | **YES** | The DID identifier (e.g., `did:example:123...`) |
| `open_id_4_vc` | string | **YES** | OpenID4VC credential URL or identifier |
| `transaction_id` | string | No | Optional blockchain transaction ID |

**Note**: If the external API returns anything other than this format, or if `success` is not `true`, we'll treat it as a failure. No, we won't try to guess what you meant.

### Error Handling (Because Things Always Go Wrong)

The integration includes retry logic with exponential backoff:

1. **Timeout Errors**: If the external API takes longer than 30 seconds (seriously?), we retry up to 3 times
2. **Connection Errors**: Network issues trigger automatic retries
3. **HTTP Errors** (4xx, 5xx): Logged and reported, no retries
4. **Graceful Degradation**: If the external API is completely unavailable, we still create the user but leave `did_registration` and `open_id_4_vc` as `None`

### Service Implementation

The external API integration is handled by `app/services/external_did_service.py`:

```python
from app.services.external_did_service import register_user_with_external_blockchain

# Usage in user registration
user_data = {
    'first_name': user.first_name,
    'middle_name': user.middle_name,
    'last_name': user.last_name,
    'email': user.email,
    'phone': user.phone,
    'address': {
        'address': user.address,
        'street': user.street,
        'city': user.city,
        'province': user.province
    }
}

response = register_user_with_external_blockchain(user_data)

if response.get('success'):
    did_registration = response.get('did_registration')
    open_id_4_vc = response.get('open_id_4_vc')
    # Save to MongoDB
else:
    # Log error, save user without blockchain fields
    logger.error(f"External DID registration failed: {response.get('message')}")
```

## Installation

### Prerequisites

- Python 3.8+
- MongoDB (running locally or remotely)
- The external blockchain service running on `127.0.0.1:5003` (obviously)

### Setup Steps

1. **Clone the repository** (or however you got this code)

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   
   Windows:
   ```bash
   venv\Scripts\activate
   ```
   
   Linux/Mac:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up MongoDB**:
   - Make sure MongoDB is running
   - Default connection: `mongodb://localhost:27017/`
   - Database name: `digital_id_system`

## Configuration

### Environment Variables

Create a `.env` file in the root directory (or just set these in your environment):

```env
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-super-secret-key-change-this-in-production

# MongoDB Configuration
MONGO_URI=mongodb://localhost:27017/digital_id_system

# Admin Configuration
ADMIN_EMAIL=admin@digitalid.gov
ADMIN_PASSWORD=change-this-immediately

# Registration Control
REGISTRATION_ENABLED=true
```

### External API Configuration

The external blockchain API endpoint is configured in `app/external_api_config.py`:

```python
EXTERNAL_BLOCKCHAIN_CONFIG = {
    'base_url': 'http://127.0.0.1:5003',
    'endpoints': {
        'register_did': '/api/v1/did/register',
        'verify_did': '/api/v1/did/verify',
        'health_check': '/api/v1/health',
    },
    'timeout': 30,
    'max_retries': 3,
    'retry_delay': 2,
}
```

**To change the external API URL**: Edit the `base_url` value. That's it. Don't overthink it.

## Running the Application

### Start the External Blockchain Service First

Before running this application, make sure the external blockchain service is running:

```bash
# In the external blockchain project directory
python app.py  # or whatever command starts that service
```

Verify it's accessible:
```bash
curl http://127.0.0.1:5003/api/v1/health
```

Expected response:
```json
{"status": "healthy"}
```

### Start the Main Application

```bash
python app.py
```

The application will start on `http://127.0.0.1:5000`

### Start the Admin Portal

In a separate terminal:
```bash
python admin_app.py
```

The admin portal will start on `http://127.0.0.1:5001`

## API Endpoints

### User Registration

#### `POST /api/auth/register`

Registers a new user and calls the external blockchain service.

**Request Body:**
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

**Success Response (200):**
```json
{
    "success": true,
    "message": "User registered successfully",
    "user_id": "507f1f77bcf86cd799439011",
    "digital_id": "DID-123-45-6789",
    "did_registration": "did:example:123456789abcdefghi",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz789"
}
```

**Failure Response (400/500):**
```json
{
    "success": false,
    "message": "Registration failed: Email already exists",
    "error_code": "EMAIL_EXISTS"
}
```

### User Login

#### `POST /api/auth/login`

Authenticates a user.

**Request Body:**
```json
{
    "email": "john.doe@example.com",
    "password": "SecurePassword123!"
}
```

**Response (200):**
```json
{
    "success": true,
    "message": "Login successful",
    "user_id": "507f1f77bcf86cd799439011",
    "email": "john.doe@example.com",
    "role": "citizen"
}
```

### Get User Profile

#### `GET /api/users/profile`

Returns the current user's profile information.

**Response (200):**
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
    "address": {
        "address": "123 Main Street",
        "street": "Main Street",
        "city": "Toronto",
        "province": "Ontario"
    },
    "created_at": "2025-01-15T10:30:00Z"
}
```

## Testing External API Integration

### Command Line Testing

We've included CLI commands to test the external API integration (because you'll need them):

#### 1. Check External API Health

```bash
flask external-api-status
```

Expected output:
```
Checking external blockchain API health at http://127.0.0.1:5003...
✓ External blockchain API is healthy
```

#### 2. Test DID Registration

```bash
flask test-external-api
```

This sends a test registration request with sample data:
```json
{
    "first_name": "Test",
    "middle_name": "User",
    "last_name": "Registration",
    "email": "test@example.com",
    "phone": "+1234567890",
    "address": {
        "address": "123 Test Street",
        "street": "Test Street",
        "city": "Test City",
        "province": "Test Province"
    }
}
```

Expected output if successful:
```
Testing external DID registration...
✓ External DID registration successful
DID: did:example:123456789abcdefghi
OpenID4VC: https://issuer.example.com/credentials/xyz789
```

### Manual API Testing with cURL

#### Health Check:
```bash
curl -X GET http://127.0.0.1:5003/api/v1/health
```

#### DID Registration:
```bash
curl -X POST http://127.0.0.1:5003/api/v1/did/register \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

### Python Testing Script

Create a file `test_external_api.py`:

```python
import requests
import json

BASE_URL = "http://127.0.0.1:5003"

def test_health():
    """Test the health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_did_registration():
    """Test DID registration"""
    print("Testing DID registration...")
    data = {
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
    
    response = requests.post(
        f"{BASE_URL}/api/v1/did/register",
        json=data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

if __name__ == "__main__":
    test_health()
    test_did_registration()
```

Run it:
```bash
python test_external_api.py
```

## Troubleshooting

### Issue: "Failed to connect to external DID service"

**Symptoms:**
- User registration works but DID fields are `None`
- Logs show connection timeout errors

**Solution:**
1. Check if the external blockchain service is actually running:
   ```bash
   curl http://127.0.0.1:5003/api/v1/health
   ```
2. If not running, start the external blockchain service
3. Verify the URL in `app/external_api_config.py` matches the actual service URL
4. Check firewall settings (Windows likes to block localhost sometimes)

### Issue: "External DID registration failed"

**Symptoms:**
- External API is reachable but returns `success: false`
- Error message in response indicates what went wrong

**Solution:**
1. Check the external API logs for detailed error information
2. Verify the request data format matches the expected structure
3. Ensure all required fields are present in the request
4. Check if the external blockchain service has sufficient resources (disk space, network, etc.)

### Issue: Digital ID Generation Conflicts

**Symptoms:**
- User registration fails with "Digital ID already exists"

**Solution:**
This is extremely rare (1 in 9 billion chance) but possible. The system will automatically retry with a new ID. If it keeps failing, check your MongoDB for corrupt data.

### Issue: MongoDB Connection Errors

**Symptoms:**
- Application won't start
- Error: "Failed to connect to MongoDB"

**Solution:**
1. Verify MongoDB is running:
   ```bash
   # Windows
   net start MongoDB
   
   # Linux/Mac
   sudo systemctl status mongod
   ```
2. Check `MONGO_URI` in your `.env` file
3. Ensure MongoDB port (27017) is not blocked

### Issue: Session/Authentication Problems

**Symptoms:**
- Users get logged out randomly
- "Unauthorized" errors

**Solution:**
1. Set a proper `SECRET_KEY` in `.env` (not the default one)
2. Clear browser cookies
3. Restart the Flask application

## Digital ID Format

The system generates unique Digital IDs in SSN-like format:

**Format**: `DID-XXX-XX-XXXX`

**Example**: `DID-123-45-6789`

- Part 1: 3 random digits
- Part 2: 2 random digits
- Part 3: 4 random digits

Each Digital ID is guaranteed to be unique through MongoDB uniqueness constraints.

## Database Schema

### Users Collection

```javascript
{
    "_id": ObjectId("507f1f77bcf86cd799439011"),
    "email": "john.doe@example.com",
    "password_hash": "hashed_password",
    "role": "citizen",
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
    "created_at": ISODate("2025-01-15T10:30:00Z"),
    "updated_at": ISODate("2025-01-15T10:30:00Z")
}
```

### Key Fields Explained

| Field | Type | Description |
|-------|------|-------------|
| `digital_id` | string | Unique SSN-like ID (DID-XXX-XX-XXXX) |
| `did_registration` | string | DID from external blockchain (e.g., did:example:123...) |
| `open_id_4_vc` | string | OpenID4VC credential URL from external blockchain |
| `email` | string | Unique user email |
| `role` | string | User role: "citizen", "issuer", "verifier", or "admin" |

## Security Considerations

1. **Password Security**: Passwords are hashed using Werkzeug's `generate_password_hash`
2. **Session Management**: Flask sessions with secure cookies
3. **API Authentication**: Session-based authentication for protected endpoints
4. **External API Communication**: Consider implementing API keys or JWT tokens for production
5. **HTTPS**: Use HTTPS in production (seriously, don't skip this)

## Production Deployment Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `FLASK_ENV=production`
- [ ] Use a production-grade WSGI server (Gunicorn, uWSGI)
- [ ] Enable HTTPS/TLS
- [ ] Configure MongoDB authentication
- [ ] Set up proper logging (not just console output)
- [ ] Implement rate limiting
- [ ] Add API authentication for external blockchain calls
- [ ] Set up monitoring and alerting
- [ ] Configure backup for MongoDB
- [ ] Review and update `EXTERNAL_BLOCKCHAIN_CONFIG` timeout values
- [ ] Test failover scenarios when external API is down

## Support and Maintenance

### Logs

Application logs include:
- User registration attempts
- External API calls and responses
- Authentication events
- Errors and warnings

Check logs for debugging:
```bash
# The application logs to console by default
# In production, configure proper logging to files
```

### Monitoring External API

Key metrics to monitor:
- External API response time (should be < 30 seconds)
- External API success rate (should be > 95%)
- External API availability (should be 99%+)
- Number of retries per request

## License

[Your license here]

## Contact

[Your contact information here]

---

**Last Updated**: October 2025

**Note**: This documentation assumes the external blockchain service is properly implemented and follows the API contract specified above. If it doesn't, well, that's a different problem to solve.