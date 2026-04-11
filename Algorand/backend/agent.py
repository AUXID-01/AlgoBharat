import logging
import os
import re
from typing import Dict, Any
from httpx import Client

logger = logging.getLogger("agent")

def extract_stock(query: str) -> str:
    """Simple regex to extract common stock names for the demo."""
    stocks = ["RELIANCE", "TCS", "INFOSYS", "BTC", "APPLE", "GOOGLE"]
    query_upper = query.upper()
    for s in stocks:
        if s in query_upper:
            return s
            
    # ADD fallback extraction (DO NOT remove existing logic)
    words = re.findall(r'\b[A-Z]{2,}\b', query_upper)
    return words[0] if words else "UNKNOWN"

def decide_api_usage(user_query: str, trace_id: str) -> Dict[str, Any]:
    logger.info(f"[TRACE:{trace_id}][AGENT] Received query: {user_query}")
    
    # 1. Preprocessing & Rule-based Override
    query_lower = user_query.lower()
    premium_keywords = ["analyze", "analysis", "forecast", "trend", "predict", "future", "recommend", "insights"]
    
    stock = extract_stock(user_query)
    
    logger.info(f"[TRACE:{trace_id}][AGENT] Evaluating query intent")
    logger.info(f"[TRACE:{trace_id}][AGENT] Detected stock: {stock}")
    
    if any(keyword in query_lower for keyword in premium_keywords):
        logger.info(f"[TRACE:{trace_id}][AGENT] Rule-based override triggered → premium")
        logger.info(f"[TRACE:{trace_id}][AGENT] Decision path: RULE_BASED")
        logger.info(f"[TRACE:{trace_id}][AGENT] Decision: premium, Stock: {stock}")
        return {"decision": "premium", "stock": stock}

    # 2. LLM Decision (Strict One-Word Prompt)
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        logger.warning(f"[TRACE:{trace_id}][AGENT] GROQ_API_KEY not found, defaulting to premium fallback.")
        return {"decision": "premium", "stock": stock}

    try:
        with Client() as client:
            response = client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are an AI decision engine.\n\n"
                                "Your job is to decide whether a request requires premium paid API access.\n\n"
                                "Rules:\n"
                                "- If the request involves ANY of the following:\n"
                                "  - analysis\n"
                                "  - analyze\n"
                                "  - prediction\n"
                                "  - forecast\n"
                                "  - trend\n"
                                "  - future\n"
                                "  - recommendation\n"
                                "  - insights\n"
                                "→ return 'premium'\n\n"
                                "- If the request is simple factual lookup:\n"
                                "  - price\n"
                                "  - name\n"
                                "  - basic info\n"
                                "→ return 'free'\n\n"
                                "Return ONLY one word:\n"
                                "premium OR free"
                            )
                        },
                        {
                            "role": "user",
                            "content": user_query
                        }
                    ],
                    "temperature": 0.0,
                    "max_tokens": 10
                },
                timeout=5.0
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"].strip().lower()
            
            decision = "premium" if "premium" in content else "free"
            logger.info(f"[TRACE:{trace_id}][AGENT] Decision path: LLM")
            logger.info(f"[TRACE:{trace_id}][AGENT] Decision: {decision}, Stock: {stock}")
            return {"decision": decision, "stock": stock}

    except Exception as e:
        logger.error(f"[TRACE:{trace_id}][AGENT] LLM decision failed: {e}. Falling back to premium.")
        return {"decision": "premium", "stock": stock}
