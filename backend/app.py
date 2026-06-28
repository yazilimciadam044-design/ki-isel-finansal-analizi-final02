from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from .agent import FinanceAgent

# FastAPI Uygulaması
app = FastAPI(
    title="AI Kişisel Finans Asistanı API",
    description="Kullanıcıların harcamalarını analiz eden LLM tabanlı API.",
    version="1.0.0"
)

# CORS Ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Geliştirme için tüm originlere izin veriliyor
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Modelleri
class AnalyzeRequest(BaseModel):
    user_input: str = Field(..., min_length=10, description="Kullanıcının harcama bilgilerini içeren serbest metin")

class AnalyzeResponse(BaseModel):
    status: str
    extracted_expenses: str = ""
    categorized_expenses: str = ""
    analysis: str = ""
    suggestions: str = ""
    chart_data: dict = {}
    message: str = ""

class BudgetAnalyzeRequest(BaseModel):
    income: float = Field(..., gt=0, description="Kullanıcının aylık geliri")
    user_input: str = Field(..., min_length=10, description="Kullanıcının harcama bilgilerini içeren serbest metin")

class BudgetAnalyzeResponse(BaseModel):
    status: str
    budget_analysis: str = ""
    message: str = ""

# Agent Instance
finance_agent = FinanceAgent()

@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_expenses(request: AnalyzeRequest):
    """
    Kullanıcıdan gelen harcama metnini alır ve AI Agent pipeline'ından geçirerek sonuçları döndürür.
    """
    result = finance_agent.analyze(request.user_input)
    
    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail=result.get("message"))
        
    return AnalyzeResponse(
        status=result.get("status"),
        extracted_expenses=result.get("extracted_expenses"),
        categorized_expenses=result.get("categorized_expenses"),
        analysis=result.get("analysis"),
        suggestions=result.get("suggestions"),
        chart_data=result.get("chart_data", {})
    )

@app.post("/budget-analysis", response_model=BudgetAnalyzeResponse)
def budget_analysis(request: BudgetAnalyzeRequest):
    """
    Kullanıcıdan gelen aylık gelir ve harcama metnini alır, 50/30/20 kuralına göre analiz eder.
    """
    result = finance_agent.analyze_budget(request.income, request.user_input)
    
    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail=result.get("message"))
        
    return BudgetAnalyzeResponse(
        status=result.get("status"),
        budget_analysis=result.get("budget_analysis")
    )

@app.get("/health")
def health_check():
    """Sağlık kontrolü endpoint'i."""
    return {"status": "ok", "message": "Finans Asistanı çalışıyor"}

if __name__ == "__main__":
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
