# Bu dosya bir kişisel finans AI agent'ının tüm prompt şablonlarını içerir.

SYSTEM_PROMPT = """Sen deneyimli bir kişisel finans danışmanısın.
Kullanıcıların harcama alışkanlıklarını analiz eder,
gereksiz giderleri tespit eder
ve net, uygulanabilir tasarruf önerileri sunarsın.
Cevapların açık, maddeli ve sade olmalıdır."""

def get_extraction_prompt(user_input: str) -> str:
    """Metinden harcama kalemlerini ve tutarlarını ayıklar (Optimize Edilmiş v2)."""
    return f"""Aşağıdaki metinden harcama kalemlerini ve tutarlarını ayıkla.
Önemli Kurallar:
1. Çıktı formatı KESİNLİKLE şu şekilde pipe-separated olmalıdır:
   [Kalem İsmi] | [Tutar] | [Para Birimi] | [Yaklaşık mı? (Evet/Hayır)]
2. Para birimini normalize et (TL, ₺, lira gibi ifadelerin hepsini "TL" olarak yaz). Tutar belirtilmemişse "0" yaz.
3. Aynı veya benzer kalemler (örn: birden fazla market veya kahve) birden fazla kez geçiyorsa bunları toplayarak tek kalem olarak birleştir.
4. Metinde "yaklaşık", "civarı", "gibi" ifadeler geçiyorsa 'Yaklaşık mı?' sütununa "Evet", yoksa "Hayır" yaz.
5. Ek açıklama veya cümle kullanma, sadece istenen formatta satır satır liste ver.

Metin:
{user_input}"""

def get_categorization_prompt(expense_list: str) -> str:
    """Harcama listesini kategorilere ayırır."""
    return f"""Aşağıdaki harcama listesini kategorilere ayır.
Kategoriler: kira, yemek, ulaşım, eğlence, abonelik, diğer

Çıktı formatı KESİNLİKLE şöyle olmalıdır:
Kategori: [kategori adı]
- [kalem ismi] | Tutar: [sadece sayısal değer] TL

Harcama Listesi:
{expense_list}"""

def get_analysis_prompt(categorized_data: str) -> str:
    """Kategorilere göre harcama analizi yapar."""
    return f"""Aşağıdaki kategorize edilmiş harcama verilerine göre detaylı bir analiz yap.
İstenenler:
- En yüksek harcama alanları
- Riskli veya gereksiz görünen kalemler
- Genel harcama örüntüsü yorumu
- Harcama Sağlık Skoru (0 en kötü, 100 en mükemmel olacak şekilde bir puan ver. Çıktının sonuna KESİNLİKLE "Sağlık Skoru: [Puan]" şeklinde ekle.)

Kategorize Edilmiş Veri:
{categorized_data}"""

def get_suggestion_prompt(analysis_result: str) -> str:
    """Analize göre tasarruf önerileri üretir."""
    return f"""Aşağıdaki analiz sonucuna dayanarak kullanıcıya tasarruf önerileri üret.
Kurallar:
- Net ve maddeli yaz.
- Gerçekçi, uygulanabilir öneriler olsun.
- 3 ile 7 öneri arasında sun.
- Her öneriyi neden yaptığını kısaca açıkla.

Analiz Sonucu:
{analysis_result}"""

def get_budget_analysis_prompt(income: float, expense_text: str) -> str:
    """Aylık gelire göre 50/30/20 bütçe analizi yapar."""
    return f"""Kullanıcının aylık geliri: {income} TL
Kullanıcının harcamaları: {expense_text}

Bu verilere dayanarak finansal bir bütçe analizi yap.
Kurallar:
- Toplam harcamayı ve kalan parayı hesapla.
- 50/30/20 kuralına göre (İhtiyaç %50, İstek %30, Tasarruf %20) kıyaslama yap.
- Kullanıcının bu kurala göre nerede olduğunu ve hangi kategoride aşım yaptığını belirt.
- Net, anlaşılır ve maddeli bir format kullan.
"""
