import time
import json
import hashlib
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

def generate_consent(user_id: str, query: str, stock: str, trace_id: str) -> Dict[str, Any]:
    """
    Creates a user consent object dictionary containing the user's ID,
    the query, extracted stock, and a UNIX timestamp.
    """
    timestamp = int(time.time())
    consent_obj = {
        "user_id": user_id,
        "query": query,
        "stock": stock,
        "timestamp": timestamp,
    }
    
    logger.info(f"[TRACE:{trace_id}][CONSENT] Generated consent for user={user_id} at {timestamp}")
    return consent_obj

def hash_consent(consent: Dict[str, Any], trace_id: str) -> str:
    """
    Converts a consent dictionary into a sorted JSON string
    and generates a SHA256 hash of it.
    """
    # Convert consent dict to JSON string with sorted keys to ensure determinism
    consent_json = json.dumps(consent, sort_keys=True)
    
    # Generate SHA256 hash
    consent_hash = hashlib.sha256(consent_json.encode("utf-8")).hexdigest()
    
    logger.info(f"[TRACE:{trace_id}][CONSENT] Hash generated: {consent_hash}")
    return consent_hash
