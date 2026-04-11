import os
import uuid
import httpx
import logging
from typing import Dict, Any

from consent import generate_consent, hash_consent
from algorand_service import send_atomic_transaction
from agent import decide_api_usage
import config


# Configure router logger
logger = logging.getLogger("router")

async def process_analyze_request(user_id: str, query: str) -> Dict[str, Any]:
    # Generate trace_id (8 characters)
    trace_id = str(uuid.uuid4())[:8]
    
    # Log request received
    logger.info(f"[TRACE:{trace_id}][ROUTER] Received analyze request for user={user_id}")
    
    # Use LLM Agent to decide free vs premium route and extract stock
    agent_result = decide_api_usage(query, trace_id)
    decision = agent_result["decision"]
    stock = agent_result["stock"]
    
    if decision == "free":
        logger.info(f"[TRACE:{trace_id}][ROUTER] Decision: free API (no payment)")
        return {
            "status": "success",
            "data": {
                "stock": stock,
                "price": 2450,
                "analysis": "Basic data retrieved successfully."
            },
            "type": "free"
        }
    
    logger.info(f"[TRACE:{trace_id}][ROUTER] Decision: premium API for stock {stock}")
    
    # ---------------------------------------------------------
    # POLICY ENGINE: Budget Evaluation
    # ---------------------------------------------------------
    logger.info(f"[TRACE:{trace_id}][POLICY] Evaluating budget constraints")
    
    if config.SPENT_BUDGET + config.API_COST > config.MAX_BUDGET:
        logger.warning(f"[TRACE:{trace_id}][POLICY] Budget exceeded — transaction blocked")
        logger.error(f"[TRACE:{trace_id}][SUMMARY] Decision=premium | Payment=FAILED | Reason=Budget limit exceeded")
        return {
            "status": "error",
            "message": "Budget limit exceeded"
        }
    
    logger.info(f"[TRACE:{trace_id}][POLICY] Budget allocation verified for this agent task")
    # ---------------------------------------------------------

    # Generate consent with query, extracted stock, and purpose
    purpose = "Premium API Analysis"
    consent = generate_consent(user_id, purpose, stock, trace_id)
    
    # Hash consent
    consent_hash = hash_consent(consent, trace_id)
    
    # Appending trace_id to the URL
    port = os.environ.get("PORT", "8000")
    url = f"http://127.0.0.1:{port}/premium-stock?query={query}&trace_id={trace_id}"
    
    async with httpx.AsyncClient() as client:
        logger.info(f"[TRACE:{trace_id}][ROUTER] Calling premium API: {url}")
        # Call external API
        response = await client.get(url)
        
        # If response is 402
        if response.status_code == 402:
            logger.info(f"[TRACE:{trace_id}][ROUTER] 402 Payment Required detected")
            logger.info(f"[TRACE:{trace_id}][ALGorand] Initializing client") # Log start for frontend
            
            # Execute real Algorand payment using atomic transaction
            try:
                logger.info(f"[TRACE:{trace_id}][ROUTER] Attempting Atomic Payment + Consent Registry")
                tx_data = send_atomic_transaction(consent_hash, purpose, trace_id)
                payment_tx_id = tx_data["payment_tx_id"]
                logger.info(f"[TRACE:{trace_id}][ROUTER] Atomic Group confirmed. Payment TX: {payment_tx_id}")
            except Exception as e:
                logger.error(f"[TRACE:{trace_id}][ERROR] Payment failed: {e}")
                logger.error(f"[TRACE:{trace_id}][SUMMARY] Decision=premium | Payment=FAILED | Reason={str(e)}")
                return {
                    "status": "error",
                    "message": "Payment failed"
                }
                
            # Retry API call with payment tx_id
            logger.info(f"[TRACE:{trace_id}][ROUTER] Retrying API call with tx_id {payment_tx_id}")
            retry_response = await client.get(f"{url}&tx_id={payment_tx_id}")
            
            if retry_response.status_code == 200:
                logger.info(f"[TRACE:{trace_id}][ROUTER] API call successful after payment")
                logger.info(f"[TRACE:{trace_id}][SUMMARY] Decision=premium | Payment=SUCCESS | Consent Anchored | tx_id={payment_tx_id}")
                
                # Increment spent budget
                config.SPENT_BUDGET += config.API_COST
                
                data = retry_response.json()
                return {
                    "status": "success",
                    "data": data,
                    "tx_id": payment_tx_id,
                    "consent_hash": consent_hash,
                    "type": "premium"
                }
            else:
                logger.error(f"[TRACE:{trace_id}][ERROR] API call failed twice after payment: {retry_response.text}")
                logger.error(f"[TRACE:{trace_id}][SUMMARY] Decision=premium | Payment=FAILED | Reason=API retry failed")
                # If API fails twice -> return error response
                raise Exception("API call failed twice after payment processing")
                
        # If API is successfully called on the first try
        elif response.status_code == 200:
            logger.info(f"[TRACE:{trace_id}][ROUTER] API call successful on first attempt")
            return {
                "status": "success",
                "data": response.json(),
                "tx_id": None,
                "consent_hash": consent_hash,
                "type": "free" # Or premium depending on logic, but usually 402 triggers the payment
            }
        else:
            logger.error(f"[TRACE:{trace_id}][ERROR] API call failed with status {response.status_code}")
            raise Exception(f"API call failed with unexpected status code {response.status_code}")
