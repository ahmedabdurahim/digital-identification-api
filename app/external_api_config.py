"""
External Blockchain API Configuration
======================================
Configuration for external blockchain service endpoints.
This API handles DID registration and OpenID 4 VC services.
"""

# External Blockchain Service Configuration
EXTERNAL_BLOCKCHAIN_CONFIG = {
    # Base URL for external blockchain service
    'base_url': 'http://127.0.0.1:5003',
    
    # Endpoints
    'endpoints': {
        'register_did': '/api/v1/did/register',  # POST endpoint for DID registration
        'verify_did': '/api/v1/did/verify',      # GET endpoint for DID verification
        'health_check': '/api/v1/health',         # GET endpoint for health check
    },
    
    # Request timeout settings (in seconds)
    'timeout': 30,
    
    # Retry settings
    'max_retries': 3,
    'retry_delay': 2,  # seconds
    
    # Request headers
    'headers': {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
    }
}


def get_did_registration_url() -> str:
    """Get the full URL for DID registration endpoint."""
    base = EXTERNAL_BLOCKCHAIN_CONFIG['base_url']
    endpoint = EXTERNAL_BLOCKCHAIN_CONFIG['endpoints']['register_did']
    return f"{base}{endpoint}"


def get_did_verification_url() -> str:
    """Get the full URL for DID verification endpoint."""
    base = EXTERNAL_BLOCKCHAIN_CONFIG['base_url']
    endpoint = EXTERNAL_BLOCKCHAIN_CONFIG['endpoints']['verify_did']
    return f"{base}{endpoint}"


def get_health_check_url() -> str:
    """Get the full URL for health check endpoint."""
    base = EXTERNAL_BLOCKCHAIN_CONFIG['base_url']
    endpoint = EXTERNAL_BLOCKCHAIN_CONFIG['endpoints']['health_check']
    return f"{base}{endpoint}"
