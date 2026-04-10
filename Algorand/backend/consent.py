import time
import json
import hashlib
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

import config

def generate_consent(principal_id: str, purpose: str, item: str, trace_id: str) -> Dict[str, Any]:
    """
    Creates a user consent object dictionary containing DPDP compliant fields.
    principal_id: User identifier granting consent.
    data_fiduciary: The entity processing the data.
    purpose: Purpose of processing.
    item: Data entity/domain subject to processing.
    """
    timestamp = int(time.time())
    
    consent_obj = {
        "principal_id": principal_id,
        "data_fiduciary": config.DATA_FIDUCIARY,
        "purpose": purpose,
        "item": item,
        "timestamp": timestamp,
    }
    
    logger.info(f"[TRACE:{trace_id}][CONSENT] Generated DPDP consent for principal={principal_id} at {timestamp}")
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
