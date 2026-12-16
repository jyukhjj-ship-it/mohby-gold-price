import os, time, requests, threading
from flask import Flask

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot FAST Binance"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")
HEADERS = {"User-Agent": "Mozilla/5.0"}

last_sent = None

def get_price():
    # 1 - Binance PAXG، سريع، بدون حظر، كل ثانية
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT", headers=HEADERS, timeout=4)
        if r.status_code == 200:
            p = round(float(r.json()['price']), 2)
            if 3000 < p < 4000:
                return p
    except: pass
    # 2 - gold-api احتياط
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=4)
        if r.status_code == 200:
            p = round(float(r.json()['price']), 2)
            if 3000 < p < 4000:
                return p
    except: pass
    return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg}, timeout=5)

print("Bot Binance started", flush=True)
while True:
    p = get_price()
    if p and p != last_sent:
        last_sent = p
        send(f"🔹 {p}")
        time.sleep(0.2)
        send(f"♦️ {p}")
    time.sleep(1)
