"""
External DID Service
====================
Service to communicate with external blockchain application for DID registration.
Handles user registration with external blockchain service and retrieves DID and OpenID 4 VC.
"""

import logging
import requests
import time
from typing import Dict, Any, Optional
from flask import current_app

from app.external_api_config import (
    EXTERNAL_BLOCKCHAIN_CONFIG,
    get_did_registration_url,
    get_did_verification_url,
    get_health_check_url
)

logger = logging.getLogger(__name__)


class ExternalDIDServiceError(Exception):
    """Custom exception for external DID service errors."""
    pass


class ExternalDIDService:
    """
    Service to communicate with external blockchain application.
    Handles DID registration and verification through external API.
    """
    
    def __init__(self):
        self.config = EXTERNAL_BLOCKCHAIN_CONFIG
        self.base_url = self.config['base_url']
        self.timeout = self.config['timeout']
        self.max_retries = self.config['max_retries']
        self.retry_delay = self.config['retry_delay']
        self.headers = self.config['headers']
    
    def check_health(self) -> bool:
        """
        Check if external blockchain service is available.
        
        Returns:
            True if service is healthy, False otherwise
        """
        try:
            url = get_health_check_url()
            response = requests.get(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"External blockchain service health check failed: {e}")
            return False
    
    def register_user_did(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Register user with external blockchain service and get DID.
        
        Args:
            user_data: Dictionary containing:
                - first_name: str
                - middle_name: Optional[str]
                - last_name: str
                - email: str
                - phone: Optional[str]
                - address: Optional[str]
                - street: Optional[str]
                - city: Optional[str]
                - province: Optional[str]
        
        Returns:
            Dictionary containing:
                - success: bool
                - did_registration: str (if successful)
                - open_id_4_vc: str (if successful)
                - message: str (if failed)
                - error: str (if failed)
        """
        try:
            url = get_did_registration_url()
            
            # Prepare request payload
            payload = {
                'first_name': user_data.get('first_name', ''),
                'middle_name': user_data.get('middle_name', ''),
                'last_name': user_data.get('last_name', ''),
                'email': user_data.get('email', ''),
                'phone': user_data.get('phone', ''),
                'address': {
                    'address': user_data.get('address', ''),
                    'street': user_data.get('street', ''),
                    'city': user_data.get('city', ''),
                    'province': user_data.get('province', '')
                }
            }
            
            logger.info(f"📤 Sending DID registration request for: {user_data.get('email')}")
            logger.debug(f"Request URL: {url}")
            
            # Make request with retries
            response = self._make_request_with_retry(
                method='POST',
                url=url,
                json_data=payload
            )
            
            if response is None:
                return {
                    'success': False,
                    'message': 'Failed to connect to external blockchain service',
                    'error': 'Connection failed after retries'
                }
            
            # Parse response
            if response.status_code == 200 or response.status_code == 201:
                response_data = response.json()
                
                # Check if registration was successful
                if response_data.get('success') or response_data.get('did_registration'):
                    logger.info(f"✅ DID registration successful for: {user_data.get('email')}")
                    return {
                        'success': True,
                        'did_registration': response_data.get('did_registration', ''),
                        'open_id_4_vc': response_data.get('open_id_4_vc', ''),
                        'transaction_id': response_data.get('transaction_id', ''),
                        'timestamp': response_data.get('timestamp', '')
                    }
                else:
                    logger.error(f"❌ DID registration failed: {response_data.get('message', 'Unknown error')}")
                    return {
                        'success': False,
                        'message': response_data.get('message', 'Registration failed'),
                        'error': response_data.get('error', 'Unknown error')
                    }
            else:
                error_message = f"HTTP {response.status_code}: {response.text}"
                logger.error(f"❌ DID registration request failed: {error_message}")
                return {
                    'success': False,
                    'message': 'External service returned error',
                    'error': error_message
                }
        
        except requests.exceptions.Timeout:
            logger.error(f"⏱️ Request timeout after {self.timeout} seconds")
            return {
                'success': False,
                'message': 'Request timeout',
                'error': 'External service did not respond in time'
            }
        
        except requests.exceptions.ConnectionError as e:
            logger.error(f"🔌 Connection error: {e}")
            return {
                'success': False,
                'message': 'Connection error',
                'error': 'Could not connect to external blockchain service'
            }
        
        except Exception as e:
            logger.error(f"❌ Unexpected error during DID registration: {e}")
            return {
                'success': False,
                'message': 'Unexpected error occurred',
                'error': str(e)
            }
    
    def verify_did(self, did: str) -> Dict[str, Any]:
        """
        Verify a DID with the external blockchain service.
        
        Args:
            did: DID to verify
        
        Returns:
            Verification result
        """
        try:
            url = f"{get_did_verification_url()}/{did}"
            
            logger.info(f"🔍 Verifying DID: {did}")
            
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"✅ DID verification successful")
                return {
                    'success': True,
                    'verified': result.get('verified', False),
                    'did': did,
                    'details': result
                }
            else:
                logger.warning(f"⚠️ DID verification failed: HTTP {response.status_code}")
                return {
                    'success': False,
                    'verified': False,
                    'did': did,
                    'error': response.text
                }
        
        except Exception as e:
            logger.error(f"❌ DID verification error: {e}")
            return {
                'success': False,
                'verified': False,
                'did': did,
                'error': str(e)
            }
    
    def _make_request_with_retry(
        self,
        method: str,
        url: str,
        json_data: Optional[Dict[str, Any]] = None
    ) -> Optional[requests.Response]:
        """
        Make HTTP request with automatic retries.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Request URL
            json_data: JSON payload for POST requests
        
        Returns:
            Response object or None if all retries failed
        """
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Attempt {attempt + 1}/{self.max_retries} - {method} {url}")
                
                if method.upper() == 'POST':
                    response = requests.post(
                        url,
                        json=json_data,
                        headers=self.headers,
                        timeout=self.timeout
                    )
                elif method.upper() == 'GET':
                    response = requests.get(
                        url,
                        headers=self.headers,
                        timeout=self.timeout
                    )
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                # If successful, return immediately
                if response.status_code < 500:
                    return response
                
                # Server error - retry
                logger.warning(f"Server error (HTTP {response.status_code}), retrying...")
                
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                logger.warning(f"Request failed: {e}, retrying...")
            
            # Wait before retry (except on last attempt)
            if attempt < self.max_retries - 1:
                time.sleep(self.retry_delay)
        
        logger.error(f"All {self.max_retries} attempts failed")
        return None


# Global service instance
_external_did_service = None


def get_external_did_service() -> ExternalDIDService:
    """Get the global external DID service instance."""
    global _external_did_service
    
    if not _external_did_service:
        _external_did_service = ExternalDIDService()
    
    return _external_did_service


def register_user_with_external_blockchain(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to register user with external blockchain service.
    
    Args:
        user_data: User registration data
    
    Returns:
        Registration result with DID and OpenID 4 VC
    """
    service = get_external_did_service()
    return service.register_user_did(user_data)
