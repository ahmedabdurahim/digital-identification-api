# Starting the Digital Identification System

## Quick Start Guide

This guide walks you through starting all components of the Digital Identification System. Yes, there are multiple services to start, and yes, they all need to be running. Welcome to microservices.

## Prerequisites

Before you start anything, make sure you have:

- [ ] Python 3.8+ installed
- [ ] MongoDB running
- [ ] The external blockchain service project (running on port 5003)
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Coffee (optional but recommended)

## System Components

You need to start **four** separate services. In this order:

1. **MongoDB** - Database (obviously)
2. **External Blockchain Service** - DID registration (port 5003)
3. **Main Application** - User portal (port 5000)
4. **Admin Portal** - Admin dashboard (port 5001)

## Step-by-Step Startup

### Step 1: Start MongoDB

MongoDB needs to be running before anything else works.

**Windows**:
```bash
# Start MongoDB service
net start MongoDB

# Or if you installed it manually
mongod --dbpath "C:\data\db"
```

**Linux/Mac**:
```bash
# Start MongoDB service
sudo systemctl start mongod

# Verify it's running
sudo systemctl status mongod
```

**Verify MongoDB is Running**:
```bash
mongosh
# You should see a MongoDB shell prompt
# Type 'exit' to leave
```

### Step 2: Start External Blockchain Service

This service **must** be running before you register users, or they'll just get saved without blockchain fields.

**Navigate to your external blockchain service directory**:
```bash
cd /path/to/your/blockchain-service
```

**Activate virtual environment** (if applicable):
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**Start the service**:
```bash
python app.py
```

**Expected Output**:
```
 * Running on http://127.0.0.1:5003
 * Blockchain service initialized
 * Ready to receive DID registration requests
```

**Verify it's working**:
```bash
# In a separate terminal
curl http://127.0.0.1:5003/api/v1/health
```

Expected response:
```json
{"status": "healthy"}
```

If you don't get this response, fix the blockchain service before continuing. Seriously.

### Step 3: Start Main Application (User Portal)

This is the main application that users interact with.

**Open a new terminal** and navigate to the digital identification API directory:
```bash
cd /path/to/digital-identification-api
```

**Activate virtual environment**:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**Set environment variables** (optional but recommended):
```bash
# Windows PowerShell
$env:FLASK_ENV = "development"
$env:FLASK_APP = "app.py"

# Linux/Mac
export FLASK_ENV=development
export FLASK_APP=app.py
```

**Start the application**:
```bash
python app.py
```

**Expected Output**:
```
 * Running on http://127.0.0.1:5000
 * External Blockchain Integration Mode
 * External API URL: http://127.0.0.1:5003
 * MongoDB connected successfully
```

**Access the application**:
- Open your browser and go to: `http://127.0.0.1:5000`
- You should see the home page

### Step 4: Start Admin Portal

The admin portal runs separately so admins can manage the system without interfering with user operations.

**Open another new terminal** (yes, another one) and navigate to the same directory:
```bash
cd /path/to/digital-identification-api
```

**Activate virtual environment**:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**Start the admin portal**:
```bash
python admin_app.py
```

**Expected Output**:
```
 * Running on http://127.0.0.1:5001
 * Admin portal initialized
 * MongoDB connected successfully
```

**Access the admin portal**:
- Open your browser and go to: `http://127.0.0.1:5001`
- Login with admin credentials

**Default Admin Credentials** (change these immediately):
- Email: `admin@digitalid.gov`
- Password: `admin123` (or whatever you set in your config)

## Verification Checklist

After starting all services, verify everything is working:

### 1. Check MongoDB Connection
```bash
flask shell
>>> from app import mongo
>>> mongo.db.command('ping')
{'ok': 1.0}
```

### 2. Check External Blockchain Service
```bash
flask external-api-status
```

Expected: `✓ External blockchain API is healthy`

### 3. Test User Registration
```bash
flask test-external-api
```

This sends a test registration request to verify the integration works.

### 4. Test Web Interface

**User Portal** (`http://127.0.0.1:5000`):
- [ ] Home page loads
- [ ] Can access registration page
- [ ] Can access login page

**Admin Portal** (`http://127.0.0.1:5001`):
- [ ] Admin login page loads
- [ ] Can login with admin credentials
- [ ] Dashboard displays

## Stopping the System

To stop all services gracefully:

1. **Stop Admin Portal**: Press `Ctrl+C` in the admin portal terminal
2. **Stop Main Application**: Press `Ctrl+C` in the main app terminal
3. **Stop External Blockchain Service**: Press `Ctrl+C` in the blockchain service terminal
4. **Stop MongoDB** (optional):
   ```bash
   # Windows
   net stop MongoDB
   
   # Linux/Mac
   sudo systemctl stop mongod
   ```

## Troubleshooting

### Issue: "Failed to connect to MongoDB"

**Solution**:
1. Verify MongoDB is running: `mongosh`
2. Check connection string in your config
3. Ensure MongoDB port (27017) is not blocked

### Issue: "External blockchain API is not healthy"

**Solution**:
1. Verify the blockchain service is running on port 5003
2. Check for errors in the blockchain service terminal
3. Try accessing `http://127.0.0.1:5003/api/v1/health` in your browser
4. Restart the blockchain service if needed

### Issue: "Port already in use"

**Symptoms**:
```
OSError: [WinError 10048] Only one usage of each socket address (protocol/network address/port) is normally permitted
```

**Solution**:
1. Another instance is already running on that port
2. Find and kill the process:
   ```bash
   # Windows
   netstat -ano | findstr :5000
   taskkill /PID <pid> /F
   
   # Linux/Mac
   lsof -i :5000
   kill -9 <pid>
   ```

### Issue: "Cannot import name..."

**Symptoms**:
```
ImportError: cannot import name 'X' from 'Y'
```

**Solution**:
1. Make sure you're in the virtual environment
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Issue: Session/Cookie Problems

**Symptoms**:
- Can't stay logged in
- "Unauthorized" errors

**Solution**:
1. Clear browser cookies
2. Ensure `SECRET_KEY` is set in your environment/config
3. Restart the application

## Production Deployment

For production deployment, DON'T use the built-in Flask development server. Use a production WSGI server instead:

### Using Gunicorn (Linux/Mac)

```bash
# Install Gunicorn
pip install gunicorn

# Start main app
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Start admin portal
gunicorn -w 2 -b 0.0.0.0:5001 admin_app:app
```

### Using Waitress (Windows)

```bash
# Install Waitress
pip install waitress

# Start main app
waitress-serve --port=5000 app:app

# Start admin portal
waitress-serve --port=5001 admin_app:app
```

### Production Checklist

Before deploying to production:

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `FLASK_ENV=production`
- [ ] Enable HTTPS/TLS
- [ ] Configure MongoDB authentication
- [ ] Set up proper logging (file-based, not console)
- [ ] Implement rate limiting
- [ ] Set up monitoring and alerting
- [ ] Configure firewall rules
- [ ] Set up automatic backups for MongoDB
- [ ] Review and update external API configuration

## Development vs Production

| Aspect | Development | Production |
|--------|-------------|------------|
| Flask Server | Built-in (`python app.py`) | Gunicorn/uWSGI |
| HTTPS | Optional | **Required** |
| Debug Mode | Enabled | **Disabled** |
| MongoDB Auth | Optional | **Required** |
| Logging | Console | File-based + Monitoring |
| Secret Key | Any value | Strong random value |
| External API | localhost:5003 | Proper domain/IP |

## Useful Commands

### Flask CLI Commands

```bash
# Check external blockchain API status
flask external-api-status

# Test external DID registration
flask test-external-api

# Create admin user (if needed)
flask create-admin --email admin@example.com --password SecurePass123

# Open Flask shell for debugging
flask shell
```

### MongoDB Commands

```bash
# Connect to MongoDB
mongosh

# Show databases
show dbs

# Use digital ID database
use digital_id_system

# Show collections
show collections

# Query users
db.users.find().pretty()

# Count users
db.users.countDocuments()

# Find user by email
db.users.findOne({email: "user@example.com"})
```

## Quick Reference

### Service Ports

| Service | Port | URL |
|---------|------|-----|
| Main Application | 5000 | `http://127.0.0.1:5000` |
| Admin Portal | 5001 | `http://127.0.0.1:5001` |
| External Blockchain | 5003 | `http://127.0.0.1:5003` |
| MongoDB | 27017 | `mongodb://localhost:27017` |

### Key Files

| File | Purpose |
|------|---------|
| `app.py` | Main application entry point |
| `admin_app.py` | Admin portal entry point |
| `app/external_api_config.py` | External blockchain API configuration |
| `app/__init__.py` | Application factory |
| `requirements.txt` | Python dependencies |

## Support

If you encounter issues not covered in this guide:

1. Check application logs in the terminal
2. Verify all services are running and accessible
3. Review the README.md for detailed documentation
4. Check the external blockchain service logs

---

**Last Updated**: October 2025

**Note**: This guide assumes you're running everything locally for development. Production deployment requires additional configuration for security, scalability, and reliability.