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

last_price = None
pending_price = None
pending_count = 0

def get_price():
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(r.json()['items'][0]['curr'], 2)
    except: pass
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(float(r.json()['price']), 2)
    except: pass
    return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    r = requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg})
    print("send:", r.status_code, flush=True)

print("Bot started", flush=True)
while True:
    p = get_price()
    print("price raw:", p, "last:", last_price, flush=True)
    if p:
        if last_price is None:
            last_price = p
        elif abs(p - last_price) <= 1.00:
            last_price = p
            pending_price = None
            pending_count = 0
        else:
            if pending_price is not None and abs(p - pending_price) <= 1.00:
                pending_count += 1
                if pending_count >= 1:
                    last_price = p
                    pending_price = None
                    pending_count = 0
            else:
                pending_price = p
                pending_count = 0
                p = last_price
        send(f"🔹 {round(last_price, 2)}")
        time.sleep(1)
        send(f"♦️ {round(last_price, 2)}")
    time.sleep(3)
