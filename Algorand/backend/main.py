import logging
import os
import uvicorn
from typing import Optional
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.responses import JSONResponse

import models
import router_service
import algorand_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("payment-sim")

# In-memory replay attack protection
USED_TXIDS = set()

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Premium Stock Simulator",
    description="Simulates a paid API endpoint using HTTP 402 Payment Required"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for the demo
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_request_middleware(request: Request, call_next):
    # Log when request is received
    logger.info(f"Request received: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get(
    "/premium-stock",
    response_model=models.StockResponse,
    responses={
        402: {"model": models.ErrorResponse, "description": "Payment Required"}
    }
)
async def get_premium_stock(query: str = "RELIANCE", tx_id: Optional[str] = None, trace_id: Optional[str] = "N/A"):
    # Log the incoming query
    logger.info(f"[TRACE:{trace_id}][API] Processing query: {query}")
    
    # Simple keyword mapping
    query_lower = query.lower()
    if "reliance" in query_lower:
        stock = "RELIANCE"
        price = 2450
        analysis = "Bullish trend detected"
    elif "tcs" in query_lower:
        stock = "TCS"
        price = 3900
        analysis = "Stable growth observed"
    elif "infosys" in query_lower:
        stock = "INFOSYS"
        price = 1500
        analysis = "Neutral outlook"
    else:
        stock = "UNKNOWN"
        price = 0
        analysis = "No data available"

    # Log the resolved stock
    logger.info(f"[TRACE:{trace_id}][API] Resolved stock: {stock}")

    # If tx_id is not provided or empty
    if not tx_id:
        logger.warning(f"[TRACE:{trace_id}][ROUTER] 402 returned: tx_id is missing for {stock}.")
        return JSONResponse(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            content={
                "error": "Payment Required",
                "message": f"This endpoint requires payment for {stock}. Provide tx_id."
            }
        )
        
    # Replay attack protection
    if tx_id in USED_TXIDS:
        logger.warning(f"[TRACE:{trace_id}][API] 402 returned: tx_id {tx_id} already consumed (Replay Attack blocked).")
        return JSONResponse(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            content={
                "error": "Payment Required",
                "message": "Transaction ID already used."
            }
        )
        
    # Verify the tx_id using Algorand node
    if not algorand_service.verify_transaction(tx_id):
        logger.error(f"[TRACE:{trace_id}][API] 402 returned: tx_id {tx_id} is invalid or insufficient.")
        return JSONResponse(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            content={
                "error": "Payment Verification Failed",
                "message": f"Transaction {tx_id} is invalid, not found, or amount is insufficient."
            }
        )
    
    # If tx_id is provided, return 200 and successful logic
    # Validate as successfully consumed
    USED_TXIDS.add(tx_id)
    logger.info(f"[TRACE:{trace_id}][ROUTER] 200 returned: successfully processed request for {stock} with tx_id '{tx_id}'.")
    return models.StockResponse(
        stock=stock,
        price=price,
        analysis=analysis,
        tx_id=tx_id
    )


@app.get("/demo-guide")
def demo_guide():
    return {
        "free": [
            "Price of TCS",
            "Apple stock price"
        ],
        "premium": [
            "Analyze Reliance stock",
            "Predict BTC trend",
            "Give insights on Infosys"
        ]
    }


@app.post("/analyze")
async def analyze_endpoint(request: models.AnalyzeRequest):
    try:
        result = await router_service.process_analyze_request(request.user_id, request.query)
        result["hint"] = {
            "free_examples": ["Price of TCS", "Apple stock price"],
            "premium_examples": ["Analyze Reliance stock", "Predict BTC trend", "Give insights on Infosys"]
        }
        return result
    except Exception as e:
        logger.error(f"[ROUTER] Error processing request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
