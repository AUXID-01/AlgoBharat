import logging
from typing import Optional
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.responses import JSONResponse

import models
import router_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("payment-sim")

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Premium Stock Simulator",
    description="Simulates a paid API endpoint using HTTP 402 Payment Required"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for the demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_request_middleware(request: Request, call_next):
    # Log when request is received
    logger.info(f"Request received: {request.method} {request.url}")
    response = await call_next(request)
    return response

@app.get(
    "/premium-stock",
    response_model=models.StockResponse,
    responses={
        402: {"model": models.ErrorResponse, "description": "Payment Required"}
    }
)
async def get_premium_stock(tx_id: Optional[str] = None):
    # If tx_id is not provided or empty
    if not tx_id:
        logger.warning(f"402 returned: tx_id is missing.")
        return JSONResponse(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            content={
                "error": "Payment Required",
                "message": "This endpoint requires payment. Provide tx_id."
            }
        )
    
    # If tx_id is provided, return 200 and successful logic
    logger.info(f"200 returned: successfully processed request for tx_id '{tx_id}'.")
    return models.StockResponse(
        stock="RELIANCE",
        price=2450,
        analysis="Bullish trend detected",
        tx_id=tx_id
    )

@app.post("/analyze")
async def analyze_endpoint(request: models.AnalyzeRequest):
    try:
        result = await router_service.process_analyze_request(request.user_id, request.query)
        return result
    except Exception as e:
        logger.error(f"[ROUTER] Error processing request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
