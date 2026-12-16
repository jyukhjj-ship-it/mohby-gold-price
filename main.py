import os, time, requests, threading
from flask import Flask

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot TradingView OANDA"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")
HEADERS = {"User-Agent": "Mozilla/5.0"}

last_sent = None

def get_oanda():
    # TradingView OANDA XAUUSD، نفس الشارت اللي تشوفه في TradingView
    try:
        r = requests.get("https://scanner.tradingview.com/symbol?symbol=OANDA%3AXAUUSD&fields=close%2Cbid%2Cask", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            j = r.json()
            p = round(float(j['close']), 2)
            if 3000 < p < 4000:
                return p
    except: pass
    return None

def get_fallback():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=4)
        if r.status_code == 200:
            p = round(float(r.json()['price']), 2)
            if 3000 < p < 4000:
                return p
    except: pass
    return None

def send_one(msg):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg}, timeout=5)
    except: pass

print("Bot OANDA started", flush=True)
while True:
    p = get_oanda()
    if p is None:
        p = get_fallback()
    if p and p != last_sent:
        if last_sent is not None and abs(p - last_sent) > 5.00:
            time.sleep(0.5)
            continue
        last_sent = p
        t1 = threading.Thread(target=send_one, args=(f"🔹 {p}",))
        t2 = threading.Thread(target=send_one, args=(f"♦️ {p}",))
        t1.start()
        t2.start()
        t1.join()
        t2.join()
    time.sleep(0.5)
