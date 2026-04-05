import httpx
import logging
from typing import Dict, Any

from consent import generate_consent, hash_consent
from algorand_service import send_payment
from agent import decide_api_usage

# Configure router logger
logger = logging.getLogger("router")

async def process_analyze_request(user_id: str, query: str) -> Dict[str, Any]:
    # Log request received
    logger.info(f"[ROUTER] Received analyze request for user={user_id}")
    
    # Use LLM Agent to decide free vs premium route
    decision = decide_api_usage(query)
    
    if decision == "free":
        logger.info("[ROUTER] Using free API (no payment)")
        return {
            "status": "success",
            "data": {
                "stock": "RELIANCE",
                "price": 2450
            },
            "type": "free"
        }
    
    # Generate consent
    consent = generate_consent(user_id, "stock_data", "analysis")
    logger.info("[ROUTER] Consent generated")
    
    # Hash consent
    consent_hash = hash_consent(consent)
    logger.info("[ROUTER] Consent hash created")
    
    logger.info("[ROUTER] Consent generated and hashed")
    
    url = "http://localhost:8000/premium-stock"
    
    async with httpx.AsyncClient() as client:
        # Call external API
        response = await client.get(url)
        
        # If response is 402
        if response.status_code == 402:
            logger.info("[ROUTER] 402 Payment Required detected")
            logger.info("[ROUTER] Triggering Algorand payment")
            
            # Execute real Algorand payment
            try:
                tx_id = send_payment(consent_hash)
            except Exception as e:
                logger.error(f"[ROUTER] Algorand payment failed: {e}")
                raise Exception(f"Algorand payment failed: {str(e)}")
                
            logger.info(f"[ROUTER] Payment completed: {tx_id}")
            
            # Retry API call with payment tx_id
            retry_response = await client.get(f"{url}?tx_id={tx_id}")
            
            # If successful after retry
            if retry_response.status_code == 200:
                logger.info("[ROUTER] API call successful after payment")
                return {
                    "status": "success",
                    "data": retry_response.json(),
                    "tx_id": tx_id,
                    "consent_hash": consent_hash
                }
            else:
                # If API fails twice -> return error response
                raise Exception("API call failed twice after payment processing")
                
        # If API is successfully called on the first try
        elif response.status_code == 200:
            logger.info("[ROUTER] API call successful on first attempt")
            return {
                "status": "success",
                "data": response.json(),
                "tx_id": None,
                "consent_hash": consent_hash
            }
        else:
            raise Exception("API call failed with unexpected status code")
