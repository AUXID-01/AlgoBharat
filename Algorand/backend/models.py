from pydantic import BaseModel

class ErrorResponse(BaseModel):
    error: str
    message: str

class StockResponse(BaseModel):
    stock: str
    price: int
    analysis: str
    tx_id: str

class AnalyzeRequest(BaseModel):
    user_id: str
    query: str
