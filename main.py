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

# --- هنا الوزن ---
# اذا البوت زايد، حط -2.00
# اذا البوت ناقص، حط +2.00
# الحين حاطين 0.00 يعني بدون وزن
OFFSET = 0.00

def get_price():
    # 1 - gold-api = سبوت، نفس TradingView
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(float(r.json()['price']), 2)
    except:
        pass
    # 2 - goldprice.org = سبوت
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(r.json()['items'][0]['curr'], 2)
    except:
        pass
    # 3 - Binance آخر واحد، لأنه PAXG مو سبوت
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(float(r.json()['price']), 2)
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
        p = p + OFFSET
        send(f"🔹 {round(p, 2)}")
        time.sleep(1)
        send(f"♦️ {round(p - 0.50, 2)}")
    time.sleep(3)
