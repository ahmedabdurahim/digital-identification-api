# Dual Portal System Guide

## Overview

This system uses a **dual portal architecture** with separate applications for regular users and administrators. Why? Because mixing admin functions with user functions in the same interface is a recipe for confusion and security headaches.

## Architecture

### Two Separate Flask Applications

1. **Main Application** (`app.py`) - Port 5000
   - User registration and authentication
   - Profile management
   - Credential operations
   - Public-facing services

2. **Admin Portal** (`admin_app.py`) - Port 5001
   - Admin authentication
   - User management
   - System monitoring
   - Administrative operations

### Why Separate Portals?

**Security Isolation**: Admin functions are completely separated from public-facing user operations. This reduces attack surface and limits potential damage from security breaches.

**Different User Experiences**: Regular users and admins have different needs. Separate portals let us optimize each interface for its specific audience without compromise.

**Independent Scaling**: In production, you can scale user and admin portals independently based on traffic patterns. User portal gets hammered? Scale that one. Admin portal is quiet? Save resources.

**Clear Separation of Concerns**: Code organization is cleaner when admin logic isn't tangled up with user logic.

---

## Main Application (User Portal)

### Port: 5000

### URL: `http://127.0.0.1:5000`

### Purpose

The main application handles all public-facing operations:
- User registration with external blockchain DID registration
- User login and authentication
- Profile viewing and editing
- Credential management
- Government services

### Key Features

#### 1. User Registration

**Endpoint**: `/api/auth/register`

**What Happens**:
```
1. User submits registration form
2. System validates input
3. System generates Digital ID (DID-XXX-XX-XXXX)
4. System calls external blockchain service at 127.0.0.1:5003
5. External service returns DID and OpenID4VC credentials
6. System saves user + blockchain data to MongoDB
7. User receives confirmation
```

**Fields Required**:
- First name, last name (required)
- Email (required, must be unique)
- Password (required, min 8 characters)
- Middle name, phone, address (optional)

**What Gets Stored**:
```javascript
{
    "email": "user@example.com",
    "password_hash": "hashed_password",
    "first_name": "John",
    "middle_name": "Michael",
    "last_name": "Doe",
    "digital_id": "DID-123-45-6789",
    "did_registration": "did:example:123...",
    "open_id_4_vc": "https://issuer.example.com/credentials/xyz",
    "role": "citizen"
}
```

#### 2. User Authentication

**Endpoint**: `/api/auth/login`

**Method**: Session-based authentication using Flask sessions

**Session Duration**: Until browser closes or explicit logout (or server restart)

#### 3. Profile Management

**Endpoint**: `/api/users/profile`

Users can:
- View their profile information
- Update personal details (name, phone, address)
- View their Digital ID and DID
- **Cannot** change: email, password (through profile endpoint), blockchain fields

#### 4. User Interface

**Pages**:
- `/` - Home page
- `/login` - Login page
- `/register` - Registration page
- `/dashboard` - User dashboard (after login)
- `/profile` - User profile page
- `/credentials` - User credentials page

### Starting the Main Application

```bash
cd /path/to/digital-identification-api
python app.py
```

Access at: `http://127.0.0.1:5000`

---

## Admin Portal

### Port: 5001

### URL: `http://127.0.0.1:5001`

### Purpose

The admin portal handles all administrative operations:
- Admin authentication
- User management (view, create, edit, delete)
- System monitoring
- Audit log viewing
- Configuration management

### Key Features

#### 1. Admin Authentication

**Endpoint**: `/api/admin/login`

**Separate from User Authentication**: Admin sessions are completely separate from user sessions. An admin can't accidentally log in through the user portal and vice versa.

**Default Admin Credentials** (CHANGE THESE):
- Email: `admin@digitalid.gov`
- Password: Set during initial setup

#### 2. User Management

**Create Users**:
- Admins can create users directly
- Same flow as user registration (including external blockchain call)
- Can specify user role (citizen, issuer, verifier)

**View Users**:
- List all users in the system
- Filter by role, registration date, etc.
- View user details including blockchain fields

**Edit Users**:
- Update user information
- Change user roles
- **Cannot** edit blockchain fields (those are immutable once set)

**Delete Users** (if implemented):
- Soft delete (mark as inactive)
- Maintain audit trail

#### 3. System Monitoring

**Dashboard**:
- Total users count
- Recent registrations
- External blockchain API health status
- System statistics

**Audit Logs**:
- View all system operations
- Filter by user, action type, date
- Export logs for compliance

#### 4. Admin Interface

**Pages**:
- `/admin/` - Admin home (redirects to login if not authenticated)
- `/admin/login` - Admin login page
- `/admin/dashboard` - Admin dashboard
- `/admin/users` - User management page
- `/admin/users/create` - Create new user
- `/admin/users/<id>` - View/edit specific user
- `/admin/audit-logs` - System audit logs

### Starting the Admin Portal

```bash
cd /path/to/digital-identification-api
python admin_app.py
```

Access at: `http://127.0.0.1:5001`

---

## Shared Components

Both portals share these core components:

### 1. MongoDB Database

**Connection**: Both applications connect to the same MongoDB instance

**Collections**:
- `users` - All user accounts (citizens and admins)
- `credentials` - User credentials
- `audit_logs` - System audit logs
- `government_entities` - Government service providers

### 2. External Blockchain Integration

**Service Location**: `http://127.0.0.1:5003`

**Used By**: Both portals when creating new users

**Configuration**: `app/external_api_config.py` (shared by both applications)

### 3. Data Models

**Location**: `app/models/`

**Shared Models**:
- `user.py` - User and CitizenProfile models
- `credential.py` - Credential models
- `audit.py` - Audit log models

### 4. Services

**Location**: `app/services/`

**Shared Services**:
- `external_did_service.py` - External blockchain API client
- `id_card_service.py` - ID card generation
- `face_recognition_service.py` - Biometric services

---

## Configuration

### Separate Configuration Files

Both portals can use different configurations while sharing core settings:

**Main Application** (`app.py`):
```python
app.config['SESSION_COOKIE_NAME'] = 'user_session'
app.config['SERVER_NAME'] = 'localhost:5000'
```

**Admin Portal** (`admin_app.py`):
```python
app.config['SESSION_COOKIE_NAME'] = 'admin_session'
app.config['SERVER_NAME'] = 'localhost:5001'
```

**Shared Config** (`app/config.py`):
```python
MONGO_URI = 'mongodb://localhost:27017/digital_id_system'
SECRET_KEY = 'your-secret-key'
EXTERNAL_BLOCKCHAIN_URL = 'http://127.0.0.1:5003'
```

### Environment Variables

Set these before starting either portal:

```bash
# Windows PowerShell
$env:FLASK_ENV = "development"
$env:SECRET_KEY = "your-secret-key"
$env:MONGO_URI = "mongodb://localhost:27017/digital_id_system"

# Linux/Mac
export FLASK_ENV=development
export SECRET_KEY=your-secret-key
export MONGO_URI=mongodb://localhost:27017/digital_id_system
```

---

## Role-Based Access Control (RBAC)

### User Roles

| Role | Access | Portal |
|------|--------|--------|
| `citizen` | Standard user operations | Main (5000) |
| `issuer` | Issue credentials | Main (5000) |
| `verifier` | Verify credentials | Main (5000) |
| `admin` | Full system access | Admin (5001) |

### Access Control Implementation

**Decorators** (`app/utils/decorators.py`):
```python
@login_required  # Require any authenticated user
@admin_required  # Require admin role
@role_required('issuer')  # Require specific role
```

**Example Usage**:
```python
@admin_bp.route('/dashboard')
@login_required
@admin_required
def admin_dashboard():
    # Only accessible by authenticated admins
    pass
```

---

## Session Management

### Separate Sessions

User portal and admin portal maintain **completely separate sessions**:

**User Session Cookie**: `user_session`
**Admin Session Cookie**: `admin_session`

This means:
- An admin logged into the admin portal is NOT logged into the user portal
- A user logged into the user portal CANNOT access admin functions
- Sessions don't interfere with each other

### Session Storage

**Development**: Flask's default encrypted cookie sessions

**Production**: Consider using Redis or Memcached for scalability:
```python
from flask_session import Session
app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.from_url('redis://localhost:6379')
Session(app)
```

---

## Development Workflow

### Running Both Portals Simultaneously

You need **three terminal windows**:

**Terminal 1** - External Blockchain Service:
```bash
cd /path/to/blockchain-service
python app.py
# Runs on port 5003
```

**Terminal 2** - Main Application:
```bash
cd /path/to/digital-identification-api
python app.py
# Runs on port 5000
```

**Terminal 3** - Admin Portal:
```bash
cd /path/to/digital-identification-api
python admin_app.py
# Runs on port 5001
```

### Testing Both Portals

**Test User Portal**:
1. Open `http://127.0.0.1:5000`
2. Register a new user
3. Login with created user
4. View profile and dashboard

**Test Admin Portal**:
1. Open `http://127.0.0.1:5001`
2. Login with admin credentials
3. View user list (should include the user you just created)
4. Create a new user through admin interface

---

## Production Deployment

### Deployment Strategy

**Option 1: Same Server, Different Ports** (Simple)
```
Server (example.com)
├── Main App: https://example.com (reverse proxy to port 5000)
└── Admin: https://admin.example.com (reverse proxy to port 5001)
```

**Option 2: Separate Servers** (More Secure)
```
User Server (app.example.com)
└── Main App: https://app.example.com

Admin Server (admin.example.com)
└── Admin Portal: https://admin.example.com (restricted network access)
```

### Nginx Configuration Example

```nginx
# Main Application
server {
    listen 443 ssl;
    server_name example.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# Admin Portal
server {
    listen 443 ssl;
    server_name admin.example.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # Restrict access to admin IP addresses
    allow 10.0.0.0/8;  # Internal network
    allow 203.0.113.0/24;  # Admin office
    deny all;
    
    location / {
        proxy_pass http://127.0.0.1:5001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Production Checklist

- [ ] Use production WSGI server (Gunicorn, uWSGI)
- [ ] Enable HTTPS on both portals
- [ ] Restrict admin portal access by IP/network
- [ ] Use separate SECRET_KEY for each portal
- [ ] Configure proper logging
- [ ] Set up monitoring for both portals
- [ ] Configure firewall rules
- [ ] Enable MongoDB authentication
- [ ] Set up automatic backups
- [ ] Implement rate limiting on both portals

---

## Security Considerations

### Admin Portal Security

**Additional Measures for Admin Portal**:
1. **IP Whitelisting**: Restrict access to known admin IP addresses
2. **Two-Factor Authentication** (future): Add 2FA for admin login
3. **Audit All Actions**: Log every admin operation
4. **Session Timeout**: Shorter timeout for admin sessions (15-30 minutes)
5. **Strong Password Policy**: Enforce strong passwords for admin accounts

### Network Security

**Firewall Configuration**:
```bash
# Allow user portal from anywhere
Allow port 5000 from 0.0.0.0/0

# Restrict admin portal to specific IPs
Allow port 5001 from 10.0.0.0/8
Allow port 5001 from 203.0.113.0/24
Deny port 5001 from 0.0.0.0/0
```

---

## Troubleshooting

### Issue: "Admin can't access admin portal after logging in"

**Check**:
1. Verify user role is `admin` in MongoDB:
   ```javascript
   db.users.findOne({email: "admin@digitalid.gov"})
   // role should be "admin"
   ```
2. Check session cookie name doesn't conflict
3. Clear browser cookies and try again

### Issue: "User logged into admin portal (or vice versa)"

**This shouldn't happen** because of separate session cookies, but if it does:
1. Check `SESSION_COOKIE_NAME` in both applications
2. Ensure they're different ('user_session' vs 'admin_session')
3. Clear all browser cookies
4. Restart both applications

### Issue: "Can't run both portals - port conflict"

**Check**:
```bash
# Windows
netstat -ano | findstr :5000
netstat -ano | findstr :5001

# Linux/Mac
lsof -i :5000
lsof -i :5001
```

**Solution**: Make sure you're using `python app.py` for main app and `python admin_app.py` for admin portal (not the same command twice).

---

## API Endpoints Reference

### Main Application (Port 5000)

| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/api/auth/register` | POST | User registration | No |
| `/api/auth/login` | POST | User login | No |
| `/api/auth/logout` | POST | User logout | Yes |
| `/api/users/profile` | GET | Get user profile | Yes |
| `/api/users/profile` | PUT | Update profile | Yes |
| `/api/credentials` | GET | Get user credentials | Yes |

### Admin Portal (Port 5001)

| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/api/admin/login` | POST | Admin login | No |
| `/api/admin/logout` | POST | Admin logout | Yes (Admin) |
| `/api/admin/users` | GET | List all users | Yes (Admin) |
| `/api/admin/users` | POST | Create user | Yes (Admin) |
| `/api/admin/users/<id>` | GET | Get user details | Yes (Admin) |
| `/api/admin/users/<id>` | PUT | Update user | Yes (Admin) |
| `/api/admin/audit-logs` | GET | View audit logs | Yes (Admin) |

---

## Summary

The dual portal architecture provides:

✅ **Security**: Clear separation between user and admin functions
✅ **Scalability**: Independent scaling of user and admin portals
✅ **Maintainability**: Cleaner code organization
✅ **Flexibility**: Different configurations for different audiences

**Trade-offs**:
❌ Need to run two separate applications
❌ Slightly more complex deployment
❌ Two sets of configuration to manage

Overall, the benefits far outweigh the costs, especially for a production system handling sensitive identity data.

---

**Last Updated**: October 2025

**Note**: Both portals share the same codebase and models but run as separate Flask applications with independent session management and access control.