# System Architecture: Digital Identity Management System with External Blockchain Integration

## Overview

This is a Flask-based Digital Identity Management System that integrates with an **external blockchain service** for decentralized identity management. The system handles user registration, authentication, credential management, and government services while delegating all blockchain operations to a separate service running on `http://127.0.0.1:5003`.

Why external? Because blockchain implementations are complex, resource-intensive, and change frequently enough that we don't want them tangled up in our core application logic.

---

## Table of Contents

1. [Architectural Overview](#architectural-overview)
2. [Layer-by-Layer Architecture](#layer-by-layer-architecture)
3. [External Blockchain Integration](#external-blockchain-integration)
4. [Data Flow](#data-flow)
5. [Security Architecture](#security-architecture)
6. [Scalability and Performance](#scalability-and-performance)
7. [Technology Stack](#technology-stack)

---

## Architectural Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Web UI     │  │ Admin Portal │  │  REST API    │         │
│  │  (Flask)     │  │   (Flask)    │  │  Endpoints   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Auth Routes  │  │ User Routes  │  │ Gov Services │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   BUSINESS LOGIC LAYER                          │
│  ┌──────────────────────────────────────────────────┐          │
│  │            User Service                          │          │
│  │  - Registration logic                            │          │
│  │  - Authentication                                │          │
│  │  - Profile management                            │          │
│  └──────────────────────────────────────────────────┘          │
│  ┌──────────────────────────────────────────────────┐          │
│  │         External DID Service                     │          │
│  │  - HTTP client for blockchain API                │          │
│  │  - Retry logic & error handling                  │          │
│  │  - Health check monitoring                       │          │
│  └──────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                    DATA PERSISTENCE LAYER                       │
│  ┌──────────────────────────────────────────────────┐          │
│  │                  MongoDB                         │          │
│  │  - Users Collection                              │          │
│  │  - Credentials Collection                        │          │
│  │  - Audit Logs Collection                         │          │
│  │  - Government Entities Collection                │          │
│  └──────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                EXTERNAL BLOCKCHAIN SERVICE                      │
│  ┌──────────────────────────────────────────────────┐          │
│  │         Running on http://127.0.0.1:5003         │          │
│  │  - DID Registration (did:example:...)            │          │
│  │  - OpenID4VC Credential Issuance                 │          │
│  │  - Blockchain Transaction Management             │          │
│  └──────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

### Design Principles

1. **Separation of Concerns**: Blockchain logic is handled by an external service (not our problem anymore)
2. **Service-Oriented Architecture**: External blockchain service handles all DID operations via REST API
3. **Graceful Degradation**: System continues to function even when the external service decides to take a break
4. **Data Persistence**: MongoDB stores everything, including references to blockchain data
5. **Security First**: Authentication, authorization, and audit logging throughout the system
6. **Pragmatic Approach**: We accept reality - services fail, networks are unreliable, and that's okay

---

## Layer-by-Layer Architecture

### 1. Presentation Layer

**Purpose**: User interface and API endpoints

**Components**:
- **Web Application** (`app.py`): Main user-facing portal (port 5000)
- **Admin Portal** (`admin_app.py`): Admin dashboard (port 5001)
- **REST API**: JSON-based API for all operations

**Key Routes**:
- `/api/auth/*` - Authentication endpoints
- `/api/users/*` - User management
- `/api/credentials/*` - Credential operations
- `/api/admin/*` - Admin operations

**Technologies**: Flask, Jinja2 templates, Bootstrap CSS

### 2. Application Layer

**Purpose**: Route handling and request/response processing

**Components**:
- `app/routes/auth.py` - User authentication (login, register, logout)
- `app/routes/users.py` - User profile operations
- `app/routes/credentials.py` - Credential management
- `app/routes/admin_portal.py` - Admin operations
- `app/routes/government_services.py` - Government service integration

**Features**:
- Session-based authentication (Flask sessions)
- Input validation and sanitization
- Request/response formatting
- Error handling and logging

### 3. Business Logic Layer

**Purpose**: Core application logic and external integrations

#### User Service (`app/models/user.py`)

Handles all user-related operations:

```python
class UserService:
    def register_user(user_data):
        # 1. Validate user input
        # 2. Generate Digital ID (DID-XXX-XX-XXXX)
        # 3. Call external blockchain service
        # 4. Store user + blockchain refs in MongoDB
        # 5. Return success or gracefully handle failure
```

**Key Features**:
- User registration with external DID integration
- Digital ID generation (SSN-like format)
- Password hashing (Werkzeug)
- Profile management CRUD operations
- Authentication and session management

#### External DID Service (`app/services/external_did_service.py`)

The bridge to the blockchain world:

```python
class ExternalDIDService:
    def register_did(user_data):
        # 1. Format request for external API
        # 2. Send POST to http://127.0.0.1:5003/api/v1/did/register
        # 3. Retry up to 3 times if timeout/connection error
        # 4. Parse and return response
        # 5. Log everything for debugging
```

**Key Features**:
- HTTP client with retry logic (3 attempts max)
- 30-second timeout (configurable)
- Health check endpoint testing
- Comprehensive error logging
- Graceful failure handling

**Configuration** (`app/external_api_config.py`):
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

#### Digital ID Generator

Generates unique SSN-like identifiers:

```python
class DigitalIDGenerator:
    @staticmethod
    def generate_digital_id():
        # Format: DID-XXX-XX-XXXX
        # Example: DID-123-45-6789
        # Uniqueness: 1 in 9 billion collision chance
```

### 4. Data Persistence Layer

**Purpose**: Data storage and retrieval

**Database**: MongoDB

**Collections**:

#### Users Collection
```javascript
{
    "_id": ObjectId("..."),
    "email": "user@example.com",
    "password_hash": "...",
    "role": "citizen",
    "first_name": "John",
    "middle_name": "Michael",
    "last_name": "Doe",
    "digital_id": "DID-123-45-6789",
    "did_registration": "did:example:123...",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz",
    "phone": "+1234567890",
    "address": "123 Main Street",
    "street": "Main Street",
    "city": "Toronto",
    "province": "Ontario",
    "date_of_birth": "1990-01-15",
    "created_at": ISODate("..."),
    "updated_at": ISODate("...")
}
```

**Indexes**:
- `email` (unique)
- `digital_id` (unique)
- `did_registration` (unique, sparse - null allowed)

#### Credentials Collection
```javascript
{
    "_id": ObjectId("..."),
    "user_id": ObjectId("..."),
    "credential_type": "identity_card",
    "credential_data": { ... },
    "issued_date": ISODate("..."),
    "expiry_date": ISODate("..."),
    "status": "active"
}
```

#### Audit Logs Collection
```javascript
{
    "_id": ObjectId("..."),
    "user_id": ObjectId("..."),
    "action": "user_registration",
    "details": { ... },
    "ip_address": "127.0.0.1",
    "timestamp": ISODate("...")
}
```

---

## External Blockchain Integration

### Architecture Overview

Our system communicates with an external blockchain service that runs on `http://127.0.0.1:5003`. This service handles:

- DID registration
- OpenID4VC credential issuance
- Blockchain transaction management
- Cryptographic operations

Basically, all the complicated blockchain stuff that we don't want to deal with in the main application.

### Why External Integration?

**Separation of Concerns**: Blockchain operations are complex, resource-intensive, and frankly, a pain to debug. By delegating these to a dedicated service, our main application stays lean and focused on what it does best - managing users.

**Modularity**: The blockchain service can be updated, replaced, or completely rewritten without us having to touch our codebase.

**Maintainability**: Each service has one job. This makes debugging significantly less painful than having everything tangled together.

**Scalability**: Blockchain operations can be scaled independently. Need more blockchain capacity? Scale that service. Don't drag the rest of the application with it.

### Communication Protocol

**Protocol**: HTTP/REST (because apparently WebSockets would be overkill)
**Format**: JSON (standard, simple, works)
**Timeout**: 30 seconds (configurable, though 30 seconds is already generous)
**Retry Logic**: Up to 3 attempts with 2-second delays between retries
**Error Handling**: Graceful degradation when the service inevitably goes down

### Request Format

When registering a user, we send this to the external service:

**Endpoint**: `POST http://127.0.0.1:5003/api/v1/did/register`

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
    "phone": "+1234567890",
    "address": {
        "address": "123 Main Street",
        "street": "Main Street",
        "city": "Toronto",
        "province": "Ontario"
    }
}
```

### Response Format

The external service **must** return this exact structure (or we'll have problems):

**Success Response** (HTTP 200):
```json
{
    "success": true,
    "message": "DID registration successful",
    "did_registration": "did:example:123456789abcdefghi",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz789",
    "transaction_id": "optional-blockchain-tx-id"
}
```

**Required Fields**:
- `success` (boolean): Must be `true`
- `message` (string): Status message
- `did_registration` (string): The DID identifier
- `open_id_4_vc` (string): OpenID4VC credential URL

**Failure Response** (HTTP 400/500):
```json
{
    "success": false,
    "message": "Detailed error message explaining what went wrong",
    "error_code": "OPTIONAL_ERROR_CODE"
}
```

### Error Handling (Because Things Always Go Wrong)

The integration includes retry logic:

1. **Timeout Errors**: If the external API takes longer than 30 seconds, we retry up to 3 times
2. **Connection Errors**: Network issues trigger automatic retries
3. **HTTP Errors** (4xx, 5xx): Logged and reported, no retries
4. **Graceful Degradation**: If the external API is completely unavailable, we still create the user but leave `did_registration` and `open_id_4_vc` as `None`

**Example Error Log**:
```
[2025-10-06 10:30:15] WARNING: Timeout connecting to external DID service at http://127.0.0.1:5003/api/v1/did/register (attempt 1/3)
[2025-10-06 10:30:17] WARNING: Timeout connecting to external DID service at http://127.0.0.1:5003/api/v1/did/register (attempt 2/3)
[2025-10-06 10:30:19] ERROR: Failed to connect to external DID service after 3 retries
[2025-10-06 10:30:19] INFO: User registered successfully without blockchain integration (user_id: 507f...)
```

### Integration Points

Our application calls the external blockchain service at these critical points:

1. **User Registration** (`app/models/user.py::UserService.register_user`)
   - Sends user data to external service
   - Receives DID and OpenID4VC credentials back
   - Stores everything in MongoDB

2. **Admin User Creation** (`app/routes/admin_portal.py::register_user`)
   - Same flow as regular user registration
   - Plus extra admin-level logging (because admins like to know everything)

3. **Health Checks** (`app/__init__.py::external-api-status`)
   - Pings the external service to see if it's alive
   - Useful for monitoring and figuring out why things aren't working

### CLI Testing Commands

We've included CLI commands to test the external API integration:

#### Check Health:
```bash
flask external-api-status
```

Expected output:
```
Checking external blockchain API health at http://127.0.0.1:5003...
✓ External blockchain API is healthy
```

#### Test DID Registration:
```bash
flask test-external-api
```

Sends sample data and logs the response.

---

## Data Flow

### User Registration Flow

```
1. User submits registration form
   ↓
2. Flask receives POST /api/auth/register
   ↓
3. Input validation (email, password, etc.)
   ↓
4. Check if email already exists in MongoDB
   ↓
5. Generate unique Digital ID (DID-XXX-XX-XXXX)
   ↓
6. Call External DID Service:
   POST http://127.0.0.1:5003/api/v1/did/register
   ↓
7a. External service responds with success:
    - did_registration: "did:example:123..."
    - open_id_4_vc: "https://..."
    ↓
8a. Save user to MongoDB with blockchain fields
    ↓
9a. Return success response with all data
    
7b. External service fails or times out:
    ↓
8b. Save user to MongoDB without blockchain fields
    ↓
9b. Return success response with warning
    (did_registration and open_id_4_vc are null)
```

### Authentication Flow

```
1. User submits login credentials
   ↓
2. Flask receives POST /api/auth/login
   ↓
3. Query MongoDB for user by email
   ↓
4. Verify password hash
   ↓
5a. Valid credentials:
    - Create Flask session
    - Set session cookie
    - Return success response
    
5b. Invalid credentials:
    - Log failed attempt
    - Return 401 Unauthorized
```

### Profile Retrieval Flow

```
1. User requests profile data
   ↓
2. Flask receives GET /api/users/profile
   ↓
3. Check session for authentication
   ↓
4. Query MongoDB for user data
   ↓
5. Return user profile (including blockchain fields)
```

---

## Security Architecture

### Authentication

**Method**: Session-based authentication using Flask sessions

**Session Storage**: Server-side (encrypted session cookies)

**Password Security**:
- Hashed using Werkzeug's `generate_password_hash`
- Uses PBKDF2 with SHA256
- Salt automatically generated per password

**Session Configuration**:
```python
app.config['SECRET_KEY'] = 'your-secret-key'  # Change in production!
app.config['SESSION_COOKIE_SECURE'] = True   # HTTPS only in production
app.config['SESSION_COOKIE_HTTPONLY'] = True # Prevent XSS
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax' # CSRF protection
```

### Authorization

**Role-Based Access Control (RBAC)**:
- `citizen`: Standard user
- `issuer`: Can issue credentials
- `verifier`: Can verify credentials
- `admin`: Full system access

**Decorator-Based Protection**:
```python
@login_required
@admin_required
def admin_function():
    pass
```

### Data Security

**Sensitive Data**:
- Passwords: Always hashed, never stored in plaintext
- Session cookies: Encrypted and signed
- API communication: Should use HTTPS in production

**MongoDB Security**:
- Unique indexes on email and digital_id prevent duplicates
- Connection should use authentication in production
- Consider enabling MongoDB encryption at rest

### Audit Logging

All critical operations are logged:
- User registration
- Login attempts (success and failure)
- Profile updates
- Admin actions
- External API calls and responses

**Audit Log Entry Example**:
```javascript
{
    "timestamp": ISODate("2025-10-06T10:30:00Z"),
    "user_id": "507f1f77bcf86cd799439011",
    "action": "user_registration",
    "details": {
        "email": "user@example.com",
        "digital_id": "DID-123-45-6789",
        "did_registration_success": true
    },
    "ip_address": "192.168.1.100",
    "user_agent": "Mozilla/5.0..."
}
```

---

## Scalability and Performance

### Current Architecture

**Single Server Deployment**:
- Flask app on port 5000
- Admin portal on port 5001
- External blockchain service on port 5003
- MongoDB on default port 27017

This works fine for development and small-scale deployments. For production, consider:

### Scaling Strategies

#### 1. Application Layer Scaling

**Horizontal Scaling**:
- Run multiple Flask instances behind a load balancer
- Use Gunicorn or uWSGI for production WSGI server
- Session storage: Move to Redis or Memcached for shared sessions

**Load Balancer Configuration** (Nginx example):
```nginx
upstream flask_app {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    listen 80;
    location / {
        proxy_pass http://flask_app;
    }
}
```

#### 2. Database Scaling

**MongoDB Optimization**:
- Enable indexes on frequently queried fields
- Use MongoDB replica sets for redundancy
- Consider sharding for very large datasets

**Index Strategy**:
```javascript
// Email lookup (login)
db.users.createIndex({ "email": 1 }, { unique: true })

// Digital ID lookup
db.users.createIndex({ "digital_id": 1 }, { unique: true })

// DID lookup
db.users.createIndex({ "did_registration": 1 }, { unique: true, sparse: true })
```

#### 3. External Service Scaling

**Blockchain Service**:
- Scale independently from main application
- Use connection pooling
- Consider implementing a queue for DID registration requests
- Cache health check results

**Queue Implementation** (Optional):
```
User Registration Request
    ↓
Add to Redis Queue
    ↓
Background Worker picks up job
    ↓
Call External Blockchain Service
    ↓
Update MongoDB with result
```

### Performance Optimization

**Caching Strategy**:
- Cache user profiles (Redis, 5-minute TTL)
- Cache external service health check (1-minute TTL)
- Use MongoDB connection pooling

**Response Time Targets**:
- Login: < 200ms
- Registration (without blockchain): < 500ms
- Registration (with blockchain): < 2 seconds
- Profile retrieval: < 100ms

---

## Technology Stack

### Backend

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Core language |
| Flask | 2.x | Web framework |
| PyMongo | 4.x | MongoDB driver |
| Werkzeug | 2.x | Password hashing, utilities |
| Requests | 2.x | HTTP client for external API |

### Database

| Technology | Version | Purpose |
|------------|---------|---------|
| MongoDB | 5.x | Primary database |

### External Services

| Service | Location | Purpose |
|---------|----------|---------|
| External Blockchain API | `http://127.0.0.1:5003` | DID registration and OpenID4VC |

### Frontend

| Technology | Purpose |
|------------|---------|
| Jinja2 | Server-side templating |
| Bootstrap 5 | CSS framework |
| Vanilla JavaScript | Client-side interactions |

### Development Tools

| Tool | Purpose |
|------|---------|
| Flask CLI | Admin commands, testing |
| Python venv | Virtual environment |
| Git | Version control |

---

## Deployment Considerations

### Development Environment

```bash
# Start MongoDB
mongod

# Start External Blockchain Service (in separate terminal)
cd /path/to/blockchain-service
python app.py

# Start Main Application (in separate terminal)
cd /path/to/digital-identification-api
python app.py

# Start Admin Portal (in separate terminal)
python admin_app.py
```

### Production Environment

**Requirements**:
1. Production WSGI server (Gunicorn, uWSGI)
2. Reverse proxy (Nginx, Apache)
3. HTTPS/TLS certificates
4. MongoDB with authentication enabled
5. External blockchain service with proper security
6. System monitoring and logging
7. Backup strategy for MongoDB

**Example Production Setup** (Gunicorn + Nginx):

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Nginx Configuration**:
```nginx
server {
    listen 443 ssl;
    server_name digitalid.example.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Environment Variables

```env
# Production settings
FLASK_ENV=production
SECRET_KEY=random-256-bit-key
MONGO_URI=mongodb://user:pass@localhost:27017/digital_id_system

# External API (adjust if on different host)
EXTERNAL_BLOCKCHAIN_URL=http://blockchain-service:5003
```

### Monitoring

**Key Metrics to Monitor**:
- External API response time and success rate
- User registration success rate
- MongoDB query performance
- Application error rate
- Server resource usage (CPU, memory, disk)

**Logging Strategy**:
```python
import logging

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

---

## Troubleshooting

### Common Issues

#### 1. External Service Unavailable

**Symptoms**: Users registered but `did_registration` and `open_id_4_vc` are `null`

**Check**:
```bash
curl http://127.0.0.1:5003/api/v1/health
```

**Solution**: Start the external blockchain service

#### 2. MongoDB Connection Errors

**Symptoms**: Application won't start

**Check**:
```bash
mongosh
```

**Solution**: Ensure MongoDB is running and connection string is correct

#### 3. Session Issues

**Symptoms**: Users logged out randomly

**Solution**: Set a proper `SECRET_KEY` (not the default) and ensure it's consistent across restarts

---

## Future Enhancements

1. **Async External API Calls**: Use `asyncio` for non-blocking external service calls
2. **Message Queue**: Implement RabbitMQ or Redis queue for DID registration
3. **Caching Layer**: Add Redis for session storage and profile caching
4. **API Rate Limiting**: Implement per-user and per-IP rate limiting
5. **Blockchain Retry Queue**: Background job to retry failed DID registrations
6. **Monitoring Dashboard**: Real-time monitoring of external service health
7. **Multi-Region Support**: Deploy external blockchain service in multiple regions

---

**Last Updated**: October 2025

**Maintained By**: Digital Identity Development Team

**Note**: This architecture assumes the external blockchain service properly implements the API contract specified in the README and API documentation. If it doesn't comply, integration issues will occur and require debugging on the blockchain service side.