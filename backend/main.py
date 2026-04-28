import os
import yfinance as yf
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Stock Insight Agent API")

# Allow the Vite frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    ticker: str

@app.get("/api/stock/{ticker}")
async def get_stock_info(ticker: str):
    """Basic endpoint to test yfinance connectivity"""
    ticker = ticker.upper()
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "ticker": ticker,
            "currentPrice": info.get("currentPrice"),
            "marketCap": info.get("marketCap"),
            "sector": info.get("sector"),
            "forwardPE": info.get("forwardPE")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from agent import app_graph

@app.post("/api/analyze")
async def analyze_stock(request: QueryRequest):
    """Main workflow endpoint via LangGraph"""
    ticker = request.ticker.upper()
    if not ticker:
        raise HTTPException(status_code=400, detail="Ticker is required")
    
    initial_state = {
        "ticker": ticker, 
        "stock_data": {}, 
        "news_data": [], 
        "rag_context": "", 
        "final_memo": ""
    }
    
    # Run the graph synchronously for now (can be made async/streaming later)
    result = app_graph.invoke(initial_state)
    
    return {
        "status": "success",
        "ticker": ticker,
        "memo": result["final_memo"]
    }

@app.get("/health")
def health_check():
    return {"status": "ok"}
