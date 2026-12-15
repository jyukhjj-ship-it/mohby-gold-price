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

OFFSET = -3.00
last_price = None
pending_price = None

def get_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(float(r.json()['price']), 2)
    except:
        pass
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            return round(r.json()['items'][0]['curr'], 2)
    except:
        pass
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
        # --- فلتر القفزة القوي ---
        # اول مرة: خذ السعر مثل ما هو
        if last_price is None:
            last_price = p
        # اذا الفرق صغير اقل من 0.80، هذا تحرك طبيعي، اقبله
        elif abs(p - last_price) <= 0.80:
            last_price = p
            pending_price = None
        # اذا الفرق كبير، لا تصدقه من اول مرة
        else:
            # اول نقزة: احفظها بس، ولا ترسلها
            if pending_price is None:
                pending_price = p
                p = last_price
            # ثاني مرة نفس النقزة: يعني صدق، اقبلها
            elif abs(p - pending_price) <= 0.80:
                last_price = p
                pending_price = None
            # غير كذا: نقزة وهمية، تجاهلها
            else:
                pending_price = p
                p = last_price

        send(f"🔹 {round(p, 2)}")
        time.sleep(1)
        send(f"♦️ {round(p - 0.50, 2)}")
    time.sleep(3)
