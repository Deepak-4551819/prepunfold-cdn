import requests
import urllib.parse
import time
from concurrent.futures import ThreadPoolExecutor

texts = [
    "पीत वामन किसे कहा जाता है?",
    "सौर मण्डल का सबसे बड़ा ग्रह कौन सा है?",
    "पृथ्वी की आयु लगभग कितनी आंकी गई है?",
    "कांत की वायव्य राशि परिकल्पना किस पर आधारित है?",
    "लाप्लास की निहारिका परिकल्पना कब प्रस्तुत की गई थी?",
    "पृथ्वी के परिभ्रमण की गति विषुवत रेखा पर कितनी होती है?",
    "सूर्य ग्रहण कब होता है?",
    "चन्द्र ग्रहण कब होता है?",
    "अंतर्राष्ट्रीय तिथि रेखा किसे कहते हैं?",
    "ग्रीनविच माध्य समय और भारतीय मानक समय में कितना अंतर है?"
] * 5  # 50 queries

def fetch(text):
    url = f"https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=hi&tl=en&q={urllib.parse.quote(text)}"
    try:
        r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
        if r.status_code == 200:
            res = r.json()
            if isinstance(res, list) and res:
                return res[0]
    except Exception as e:
        pass
    return text

t0 = time.time()
with ThreadPoolExecutor(max_workers=15) as executor:
    results = list(executor.map(fetch, texts))
dt = time.time() - t0
print(f"Translated {len(results)} texts in {dt:.2f} seconds ({len(results)/dt:.1f} req/s)")
print("Sample:", results[0])
