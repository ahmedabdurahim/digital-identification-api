"""
Service package init. Exports external DID service.
"""
from app.services.external_did_service import get_external_did_service, ExternalDIDService

external_did_service = None  # Will be set by get_external_did_service()