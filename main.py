import os, time, requests, threading
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")

HEADERS = {"User-Agent": "Mozilla/5.0"}

last_prices = []

def get_price():
    # 1 - Yahoo Finance، نفس مصدر TradingView، ما ينقز
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            p = r.json()['chart']['result'][0]['meta']['regularMarketPrice']
            return round(float(p), 2)
    except:
        pass
    # 2 - احتياط
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(r.json()['items'][0]['curr'], 2)
    except:
        pass
    return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg})

print("Bot started", flush=True)
while True:
    p = get_price()
    if p:
        # --- فلتر قوي: خذ متوسط آخر 3 قراءات، النقزة تروح ---
        last_prices.append(p)
        if len(last_prices) > 3:
            last_prices.pop(0)
        # رتبهم وخذ اللي بالنص، مو الأعلى ولا الأوطى
        p_smooth = sorted(last_prices)[len(last_prices)//2]

        send(f"🔹 {round(p_smooth, 2)}")
        time.sleep(1)
        send(f"♦️ {round(p_smooth, 2)}")
    time.sleep(3)
