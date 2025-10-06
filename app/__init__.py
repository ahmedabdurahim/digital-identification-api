"""
Flask Application Factory for Digital Identity Platform with External Blockchain API
"""
import logging
from flask import Flask
from app.extensions import mongo, jwt
from app.config import Config
import click


def create_app(config_class=Config):
    """
    Flask application factory pattern.
    
    Args:
        config_class: Configuration class to use
        
    Returns:
        Flask: Configured Flask application
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    mongo.init_app(app)
    jwt.init_app(app)
    
    # Initialize audit middleware for request logging and RBAC
    from app.middleware.audit_middleware import AuditMiddleware
    audit_middleware = AuditMiddleware(app)
    
    logging.info("🇪🇹 Ethiopian Digital ID Platform - External Blockchain Integration Mode")
    logging.info("📡 Using external blockchain service at 127.0.0.1:5003")
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.users import users_bp
    from app.routes.issuers import issuers_bp
    from app.routes.verifiers import verifiers_bp
    from app.routes.governance import governance_bp
    from app.routes.government import government_bp
    from app.routes.credentials import credentials_bp
    from app.routes.frontend import frontend_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.signup import signup_bp
    from app.routes.user_portal import user_portal_bp
    from app.routes.government_services import gov_services_bp

    app.register_blueprint(frontend_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(signup_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(issuers_bp)
    app.register_blueprint(verifiers_bp)
    app.register_blueprint(governance_bp)
    app.register_blueprint(government_bp)
    app.register_blueprint(credentials_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(user_portal_bp)
    app.register_blueprint(gov_services_bp)
    
    # Register CLI commands
    @app.cli.command('external-api-status')
    def external_api_status():
        """Check the status of the external blockchain API service."""
        from app.services.external_did_service import get_external_did_service
        
        print("🇪🇹 Ethiopian Digital ID - External Blockchain API Status")
        print("=" * 60)
        
        service = get_external_did_service()
        
        print(f"Base URL: {service.base_url}")
        print(f"Timeout: {service.timeout}s")
        print(f"Max Retries: {service.max_retries}")
        
        print("\n🔄 Checking connectivity...")
        is_healthy = service.check_health()
        
        if is_healthy:
            print("✅ External blockchain service is available!")
        else:
            print("❌ External blockchain service is not available")
            print("   Make sure the service is running at http://127.0.0.1:5003")
    
    @app.cli.command('test-external-api')
    @click.option('--email', default='test@example.com', help='Test email address')
    def test_external_api(email):
        """Test external blockchain API with sample data."""
        from app.services.external_did_service import register_user_with_external_blockchain
        
        print("🇪🇹 Testing External Blockchain API")
        print("=" * 40)
        
        test_data = {
            'first_name': 'Test',
            'middle_name': 'User',
            'last_name': 'Account',
            'email': email,
            'phone': '+251911234567',
            'address': '123 Test Street',
            'street': 'Test Street',
            'city': 'Addis Ababa',
            'province': 'Addis Ababa'
        }
        
        print(f"📤 Sending registration request for: {email}")
        result = register_user_with_external_blockchain(test_data)
        
        if result.get('success'):
            print(f"✅ Registration successful!")
            print(f"   DID: {result.get('did_registration', 'N/A')}")
            print(f"   OpenID 4 VC: {result.get('open_id_4_vc', 'N/A')}")
        else:
            print(f"❌ Registration failed: {result.get('message', 'Unknown error')}")
    
    return app 