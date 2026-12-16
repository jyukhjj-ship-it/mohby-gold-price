import os, time, requests, threading
from flask import Flask

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is running - FINAL"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")
HEADERS = {"User-Agent": "Mozilla/5.0"}

last_sent = None

def fetch(url, key=None):
    try:
        r = requests.get(url, headers=HEADERS, timeout=5)
        if r.status_code != 200:
            return None
        j = r.json()
        if key == "gold-api":
            p = float(j['price'])
        elif key == "goldprice":
            p = float(j['items'][0]['curr'])
        else:
            p = float(j['price'])
        if 3000 < p < 4000:
            return round(p, 2)
    except:
        return None
    return None

def get_price():
    prices = []
    p1 = fetch("https://api.gold-api.com/price/XAU", "gold-api")
    if p1: prices.append(p1)
    p2 = fetch("https://data-asg.goldprice.org/dbXRates/USD", "goldprice")
    if p2: prices.append(p2)
    # مصدر ثالث احتياط
    p3 = fetch("https://api.metals.live/v1/spot", "metals")
    if p3: prices.append(p3)

    if len(prices) == 0:
        return None
    if len(prices) == 1:
        return prices[0]
    # شيل أي سعر بعيد عن الباقين أكثر من 2 دولار
    prices.sort()
    good = [p for p in prices if abs(p - prices[len(prices)//2]) <= 2.00]
    if not good:
        return None
    return round(sum(good) / len(good), 2)

def send(msg):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg}, timeout=5)
    except: pass

print("Bot FINAL started", flush=True)
while True:
    p = get_price()
    # اذا السعر الجديد بعيد أكثر من 2 عن اللي قبله، لا ترسله، هذا وهمي
    if p and last_sent is not None and abs(p - last_sent) > 2.00:
        print(f"SKIP FAKE: {p} vs {last_sent}", flush=True)
        time.sleep(2)
        continue
    if p and p != last_sent:
        last_sent = p
        send(f"🔹 {p}")
        time.sleep(1)
        send(f"♦️ {p}")
    time.sleep(2)
