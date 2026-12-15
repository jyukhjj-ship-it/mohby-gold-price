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

def get_price():
    # المصدر 1 - goldprice
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            return round(data['items'][0]['curr'], 2)
    except Exception as e:
        print(f"goldprice fail: {e}", flush=True)
    # المصدر 2 - بديل اذا الأول حظرنا
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json()
            return round(float(data['price']), 2)
    except Exception as e:
        print(f"gold-api fail: {e}", flush=True)
    # المصدر 3 - Binance PAXG
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT", headers=HEADERS, timeout=10)
        if r.status_code == 200:
            return round(float(r.json()['price']), 2)
    except Exception as e:
        print(f"binance fail: {e}", flush=True)
    return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg})

print("Bot started", flush=True)
while True:
    p = get_price()
    print(f"price: {p}", flush=True)
    if p:
        send(f"🔹 {p}\n♦️ {round(p*0.999, 2)}")
    time.sleep(10)
