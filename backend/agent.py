import os
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import yfinance as yf

# Define the State for the workflow
class AgentState(TypedDict):
    ticker: str
    stock_data: dict
    news_data: list
    rag_context: str
    final_memo: str

# --- Nodes ---

def gather_data_node(state: AgentState):
    """Fetches quantitative stock data and recent news."""
    ticker = state["ticker"]
    stock = yf.Ticker(ticker)
    info = stock.info
    news = stock.news[:3] # Get top 3 news
    
    return {
        "stock_data": {
            "currentPrice": info.get("currentPrice"),
            "forwardPE": info.get("forwardPE"),
            "marketCap": info.get("marketCap"),
        },
        "news_data": news
    }

def research_node(state: AgentState):
    """Simulates a RAG retrieval over SEC documents."""
    ticker = state["ticker"]
    # Placeholder: In a complete implementation, this queries a Vector DB
    mock_rag = f"According to recent unstructured filings, {ticker} faces potential macroeconomic headwinds but maintains a strong balance sheet."
    return {"rag_context": mock_rag}

def synthesizer_node(state: AgentState):
    """Combines data into a final analyst memo."""
    # Check if we have an API key to run a live LLM
    if not os.getenv("OPENAI_API_KEY"):
        return {
            "final_memo": f"## Investment Memo: {state['ticker']}\n\n"
                          f"**Note**: `OPENAI_API_KEY` not found. Showing mock analysis.\n\n"
                          f"**Current Price**: {state['stock_data'].get('currentPrice')}\n"
                          f"**Context**: {state['rag_context']}\n"
                          f"**Recommendation**: HOLD."
        }
        
    llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
    prompt = f"""
    You are a senior financial analyst. Write a concise investment memo for {state['ticker']}.
    
    Quantitative Data:
    {state['stock_data']}
    
    Recent News:
    {state['news_data']}
    
    Qualitative RAG Context:
    {state['rag_context']}
    
    Provide a Buy/Hold/Sell recommendation with clear bullet points. Format beautifully in Markdown.
    """
    
    response = llm.invoke([HumanMessage(content=prompt)])
    return {"final_memo": response.content}

# --- Graph Orchestration ---

workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("gather_data", gather_data_node)
workflow.add_node("research", research_node)
workflow.add_node("synthesize", synthesizer_node)

# Define edges
workflow.set_entry_point("gather_data")
workflow.add_edge("gather_data", "research")
workflow.add_edge("research", "synthesize")
workflow.add_edge("synthesize", END)

# Compile graph
app_graph = workflow.compile()
