import time
import json
import hashlib
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

def generate_consent(user_id: str, scope: str, purpose: str) -> Dict[str, Any]:
    """
    Creates a user consent object dictionary containing the user's ID,
    the scope of the consent, the specific purpose, and a UNIX timestamp.
    """
    consent_obj = {
        "user_id": user_id,
        "scope": scope,
        "purpose": purpose,
        "timestamp": int(time.time()),
    }
    
    logger.info(f"[CONSENT] Generated consent for user={user_id}")
    return consent_obj

def hash_consent(consent: Dict[str, Any]) -> str:
    """
    Converts a consent dictionary into a sorted JSON string
    and generates a SHA256 hash of it.
    """
    logger.info("[CONSENT] Hashing consent...")
    
    # Convert consent dict to JSON string with sorted keys to ensure determinism
    consent_json = json.dumps(consent, sort_keys=True)
    
    # Generate SHA256 hash
    consent_hash = hashlib.sha256(consent_json.encode("utf-8")).hexdigest()
    
    logger.info(f"[CONSENT] Hash generated: {consent_hash}")
    return consent_hash
