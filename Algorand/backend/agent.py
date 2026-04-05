import os
import logging
from httpx import Client

logger = logging.getLogger("agent")

def decide_api_usage(user_query: str) -> str:
    logger.info(f"[AGENT] Received query: {user_query}")
    
    decision = "premium" # Strict deterministic fallback route
    
    try:
        # Looking for Groq API Key
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment, triggering fallback.")
            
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
                            "content": "You are an AI decision engine.\n\nYour job is to decide whether a request requires premium paid API access.\n\nRules:\n- If request involves analysis, prediction, or detailed insights → return 'premium'\n- If request is basic info → return 'free'\n\nReturn ONLY one word:\npremium OR free"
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
            data = response.json()
            content = data["choices"][0]["message"]["content"].strip().lower()
            
            # Extra safety string parsing since LLMs can sometimes be verbose despite rules
            if "free" in content and "premium" not in content:
                decision = "free"
            elif "premium" in content:
                decision = "premium"
            else:
                decision = "premium"  # Safest fallback

    except Exception as e:
        logger.error(f"[AGENT] LLM decision failed: {e}. Falling back to 'premium'.")
        
    logger.info(f"[AGENT] Decision: {decision}")
    return decision
