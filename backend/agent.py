import os
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types
# pyrefly: ignore [missing-import]
from groq import Groq
from dotenv import load_dotenv

from .prompts import (
    SYSTEM_PROMPT,
    get_extraction_prompt,
    get_categorization_prompt,
    get_analysis_prompt,
    get_suggestion_prompt
)

class FinanceAgent:
    def __init__(self):
        # API anahtarlarını oku
        load_dotenv()
        
        # Gemini yapılandırması (Yeni SDK)
        self.gemini_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
        
        # Groq yapılandırması
        self.groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        
    def _call_llm(self, prompt: str) -> str:
        """LLM'e istek at, yanıt döndür (Gemini -> Groq fallback)."""
        try:
            # 1. Gemini'yi dene
            response = self.gemini_client.models.generate_content(
                model='gemini-1.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT
                )
            )
            return response.text
        except Exception as e:
            print(f"Gemini başarısız, Groq'a geçiliyor... Hata: {e}")
            try:
                # 2. Groq'u dene
                chat_completion = self.groq_client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT,
                        },
                        {
                            "role": "user",
                            "content": prompt,
                        }
                    ],
                    model="llama-3.3-70b-versatile",
                )
                return chat_completion.choices[0].message.content
            except Exception as e2:
                # Her iki LLM de başarısız
                raise Exception(f"Her iki LLM de yanıt vermedi. Groq hatası: {e2}")

    def analyze(self, user_input: str) -> dict:
        """Kullanıcı girişini analiz edip sonuçları döndürür."""
        try:
            print("[INFO] Adım 1 başlıyor: Harcamalar ayıklanıyor")
            extraction_prompt = get_extraction_prompt(user_input)
            extracted_expenses = self._call_llm(extraction_prompt)
            print("[OK] Adım 1 tamamlandı: Harcamalar ayıklandı")

            print("[INFO] Adım 2 başlıyor: Harcamalar kategorize ediliyor")
            categorization_prompt = get_categorization_prompt(extracted_expenses)
            categorized_expenses = self._call_llm(categorization_prompt)
            print("[OK] Adım 2 tamamlandı: Harcamalar kategorize edildi")

            print("[INFO] Adım 3 başlıyor: Analiz yapılıyor")
            analysis_prompt = get_analysis_prompt(categorized_expenses)
            analysis_result = self._call_llm(analysis_prompt)
            print("[OK] Adım 3 tamamlandı: Analiz yapıldı")

            print("[INFO] Adım 4 başlıyor: Öneriler üretiliyor")
            suggestion_prompt = get_suggestion_prompt(analysis_result)
            suggestions = self._call_llm(suggestion_prompt)
            print("[OK] Adım 4 tamamlandı: Öneriler üretildi")

            # Sağlık Skorunu analizden ayıkla
            import re
            health_score_match = re.search(r'Sağlık Skoru:\s*(\d+)', analysis_result, re.IGNORECASE)
            health_score = int(health_score_match.group(1)) if health_score_match else 50
            
            # chart_data dict'ine skoru da ekleyebiliriz veya response'a ayrı dönebiliriz.
            # Ancak app.py'da model dict dönüyor, oraya eklersek Pydantic'i de güncellememiz gerekir.
            # En temizi chart_data içine "health_score" eklemek, streamlit'te de çekmek.
            chart_data = self.parse_for_charts(categorized_expenses)
            chart_data["health_score"] = health_score

            return {
                "extracted_expenses": extracted_expenses,
                "categorized_expenses": categorized_expenses,
                "analysis": analysis_result,
                "suggestions": suggestions,
                "chart_data": chart_data,
                "status": "success"
            }
        except Exception as e:
            print(f"[ERROR] Analiz sırasında hata oluştu: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

    def parse_for_charts(self, categorized_data: str) -> dict:
        """Kategorize edilmiş metni grafik çizimi için ayrıştırır."""
        import re
        chart_dict = {}
        current_category = "Diğer"
        
        lines = categorized_data.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Kategori satırını yakala (örn: "Kategori: kira")
            cat_match = re.match(r'^Kategori:\s*(.*)', line, re.IGNORECASE)
            if cat_match:
                current_category = cat_match.group(1).strip()
                if current_category not in chart_dict:
                    chart_dict[current_category] = 0.0
                continue
            
            # Tutar satırını yakala (örn: "- ev kirası | Tutar: 5000" veya "Tutar: 5000 TL")
            amount_match = re.search(r'Tutar:\s*([\d\.,]+)', line, re.IGNORECASE)
            if amount_match:
                try:
                    # Virgülleri noktaya çevir, binlik ayracı olabilecekleri düzelt vb.
                    amount_str = amount_match.group(1).replace(',', '.')
                    # Eğer birden fazla nokta varsa (örn: 1.500.00) sadece sondakini veya hiçbirini kabul eden mantık (basitçe sonlandır)
                    if amount_str.count('.') > 1:
                        amount_str = amount_str.replace('.', '', amount_str.count('.') - 1)
                    amount = float(amount_str)
                    chart_dict[current_category] = chart_dict.get(current_category, 0.0) + amount
                except ValueError:
                    pass
        
        return chart_dict

    def analyze_budget(self, income: float, user_input: str) -> dict:
        """Aylık gelire göre 50/30/20 bütçe karşılaştırması yapar."""
        try:
            from .prompts import get_budget_analysis_prompt
            print("[INFO] Bütçe Analizi başlıyor")
            budget_prompt = get_budget_analysis_prompt(income, user_input)
            budget_result = self._call_llm(budget_prompt)
            print("[OK] Bütçe Analizi tamamlandı")
            
            return {
                "status": "success",
                "budget_analysis": budget_result
            }
        except Exception as e:
            print(f"[ERROR] Bütçe Analizi sırasında hata oluştu: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

