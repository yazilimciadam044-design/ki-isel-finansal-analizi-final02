# 💰 AI Agent Tabanlı Kişisel Finans & Harcama Asistanı

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white)
![Groq](https://img.shields.io/badge/Groq_Llama_3-F55036?style=for-the-badge&logo=meta&logoColor=white)

## 🎯 Ne Yapar?
Bu proje, kişisel harcamalarınızı serbest metin olarak girdiğinizde (örneğin bir banka SMS'i veya aklınıza gelen düz metinler) yapay zeka yardımıyla bunları analiz eder. Harcamalarınızı kategorize eder, en çok nereye para harcadığınızı tespit eder ve size özel, maddeli, uygulanabilir tasarruf önerileri sunar. 

## 🏗️ Mimari

```ascii
+-------------------+        +---------------------+        +-----------------------+
|                   |        |                     |        |  Google Gemini API    |
|   Kullanıcı       | -----> |   Streamlit (UI)    | -----> |  (Birincil LLM)       |
|  (Metin Girişi)   |        |   (frontend/)       |        |                       |
|                   |        |                     |        +-----------------------+
+-------------------+        +---------------------+                   |
                                       |                               | Fallback
                                       v                               v
                             +---------------------+        +-----------------------+
                             |                     |        |  Groq Llama 3 API     |
                             |   FastAPI Backend   | -----> |  (Yedek LLM)          |
                             |   (backend/)        |        |                       |
                             +---------------------+        +-----------------------+
```

## ⚙️ Kurulum

### Gereksinimler
- Python 3.11+
- [Gemini API Key](https://aistudio.google.com) (Google AI Studio'dan ücretsiz)
- [Groq API Key](https://console.groq.com) (Groq Console'dan ücretsiz)

### Adımlar
1. **Repo'yu klonla:**
   ```bash
   git clone https://github.com/kullanici-adiniz/ai-finans-asistani.git
   cd ai-finans-asistani
   ```
2. **Sanal ortam oluştur:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```
3. **requirements.txt kur:**
   ```bash
   pip install -r requirements.txt
   ```
4. **.env dosyasını ayarla:**
   `.env.example` dosyasını `.env` olarak yeniden adlandırın ve içine API anahtarlarınızı girin.

5. **Backend başlat:**
   ```bash
   python -m backend.app
   ```
   *Alternatif olarak: `uvicorn backend.app:app --reload`*

6. **Streamlit başlat:**
   Yeni bir terminal penceresi açın (sanal ortamı aktif etmeyi unutmayın):
   ```bash
   streamlit run frontend/streamlit_app.py
   ```

## 🚀 Streamlit Cloud'a Deploy

Projeyi Streamlit Cloud'a deploy etmek için uygulamanız gereken adımlar:

### 1. GitHub Repo Yapısı
Repo dizininizde `.gitignore` bulunduğundan ve `.env` ile `__pycache__` dosyalarının hariç tutulduğundan emin olun.
Gerekli dosyalar: `backend/`, `frontend/`, `requirements.txt`.

### 2. Streamlit'te API Key Kullanımı ve Backend Çözümü
Streamlit Cloud üzerinde FastAPI uygulamasını (backend) çalıştırmak zor olabilir. Bu nedenle doğrudan Streamlit içinden `agent.py` dosyasını çağırabilirsiniz.

Bunun için `streamlit_app.py` dosyasındaki API çağrısını (`call_api` fonksiyonunu) iptal edip, doğrudan sınıfı kullanmalısınız.

**Streamlit Cloud için kod değişikliği:**
```python
import streamlit as st
from backend.agent import FinanceAgent

# API Anahtarlarını Streamlit Secrets üzerinden al
import os
os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

# Ajanı doğrudan başlat
@st.cache_resource
def get_agent():
    return FinanceAgent()

agent = get_agent()

# Butona tıklandığında:
# result = call_api(...) YERİNE
result = agent.analyze(user_input)
```

### 3. Streamlit Cloud Secrets Ayarı
Streamlit Cloud'da uygulamanızın ayarlarına gidin (Settings -> Secrets) ve şu formatta API anahtarlarını ekleyin:
```toml
GEMINI_API_KEY="sizin_gemini_anahtariniz"
GROQ_API_KEY="sizin_groq_anahtariniz"
```

### 4. Deploy Adımları
1. Kodlarınızı GitHub'a push edin.
2. [share.streamlit.io](https://share.streamlit.io/) adresine gidin.
3. Reponuzu bağlayın.
4. "Main file path" olarak `frontend/streamlit_app.py` seçin.
5. "Advanced Settings" kısmından Secrets değerlerinizi ekleyin.
6. Deploy butonuna tıklayın!

## 📁 Dosya Yapısı
```
├── backend/
│   ├── app.py           # FastAPI uygulamasının ana giriş noktası (REST API)
│   ├── agent.py         # AI Agent kontrolcüsü ve LLM yönlendirme
│   └── prompts.py       # Prompt şablonları
├── frontend/
│   └── streamlit_app.py # Streamlit tabanlı kullanıcı arayüzü
├── .env.example         # Örnek ortam değişkenleri
├── requirements.txt     # Bağımlılıklar listesi
└── README.md            # Proje dokümantasyonu
```

## 🔄 Agent Akışı
Kullanıcı metni girdikten sonra ajan 4 adımdan geçer:
1. **Harcama Ayıklama:** Cümle içindeki kalemleri ve tutarları ayıklar.
2. **Kategorilere Ayırma:** Ayıklanan kalemleri mantıksal kategorilere (kira, market, ulaşım vs.) dağıtır.
3. **Analiz:** Kategorize edilen veriyi analiz ederek en yüksek giderleri ve riskli harcamaları belirler.
4. **Öneriler:** Analiz sonuçlarına dayanarak kişiselleştirilmiş, maddeli tasarruf önerileri üretir.

## 📝 Örnek Kullanım

**Kullanıcı Girdisi:**
> "Bu ay ev kirası 7500 TL ödedim. Market için Migros'ta 1800 TL harcadım. Spotify 59 TL, Netflix 139 TL kesti karttan. Ayrıca arabaya 800 TL benzin aldım ve hafta sonu sinemaya gittik, 350 TL tuttu."

**Beklenen Çıktı Özeti:**
- Harcamalar kategorize edilir.
- Ulaşım ve eğlence giderleri gibi kategoriler ön plana çıkarılır.
- "Aboneliklerinizi gözden geçirebilirsiniz" gibi tasarruf önerileri yeşil kutularla sunulur.

## 🛠️ Teknolojiler
- **Python** 🐍
- **FastAPI** ⚡
- **Streamlit** 👑
- **Google Gemini** 🧠
- **Groq Llama 3** 🦙
