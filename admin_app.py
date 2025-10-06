"""
Admin Portal for Ethiopian Digital Identity System
Runs on port 5001 for administrative user registration and management.
"""
from flask import Flask
from app.extensions import mongo, jwt
from app.config import Config
from app.routes.admin_portal import admin_bp
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def create_admin_app(config_class=Config):
    """
    Create Admin Portal Flask application
    
    Args:
        config_class: Configuration class to use
        
    Returns:
        Flask: Configured Flask application for admin portal
    """
    app = Flask(__name__, template_folder='app/templates')
    app.config.from_object(config_class)
    
    # Set secret key for sessions
    app.secret_key = app.config.get('SECRET_KEY', 'admin-secret-key-change-in-production')
    
    # Initialize extensions
    mongo.init_app(app)
    jwt.init_app(app)
    
    # Initialize External Blockchain Integration
    try:
        from app.services.external_did_service import get_external_did_service
        from app.external_api_config import EXTERNAL_BLOCKCHAIN_CONFIG
        
        logging.info("🇪🇹 Initializing Admin Portal with External Blockchain Integration...")
        logging.info(f"📡 External API URL: {EXTERNAL_BLOCKCHAIN_CONFIG['base_url']}")
        
        external_did_service = get_external_did_service()
        app.config['EXTERNAL_DID_SERVICE'] = external_did_service
        
        # Check if external service is available
        if external_did_service.check_health():
            logging.info("✅ External blockchain API is healthy and ready!")
        else:
            logging.warning("⚠️ External blockchain service not accessible - user registration will proceed without DID")
            
    except Exception as e:
        logging.error(f"❌ External blockchain service initialization failed: {e}")
        logging.warning("⚠️ Continuing without blockchain integration - identities will be stored locally only")
        app.config['EXTERNAL_DID_SERVICE'] = None
    
    # Register admin blueprint
    app.register_blueprint(admin_bp)
    
    # Root route redirect
    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('admin.login'))
    
    return app


if __name__ == "__main__":
    app = create_admin_app()
    print("\n" + "="*60)
    print("🇪🇹 DIGITAL IDENTITY SYSTEM - ADMIN PORTAL")
    print("="*60)
    print("📍 Admin Portal: http://localhost:5001/admin/login")
    print("👤 Default credentials: admin / admin123")
    print("📡 External Blockchain API: http://127.0.0.1:5003")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5001, debug=True) 