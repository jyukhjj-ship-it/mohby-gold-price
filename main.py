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

last_sent = None

def get_all():
    prices = []
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            p = round(float(r.json()['price']), 2)
            if 3000 < p < 4000:
                prices.append(p)
    except: pass
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            p = round(r.json()['items'][0]['curr'], 2)
            if 3000 < p < 4000:
                prices.append(p)
    except: pass
    return prices

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg})

print("Bot started", flush=True)
while True:
    prices = get_all()
    p = None
    if len(prices) == 2:
        # مصدرين، اذا الفرق كبير، واحد غلط، لا ترسل
        if abs(prices[0] - prices[1]) <= 2.00:
            p = round((prices[0] + prices[1]) / 2, 2)
        else:
            print(f"skip bad tick: {prices}", flush=True)
            time.sleep(2)
            continue
    elif len(prices) == 1:
        p = prices[0]
        # مصدر واحد، اذا نقز اكثر من 2 عن اخر سعر، تجاهله
        if last_sent is not None and abs(p - last_sent) > 2.00:
            print(f"skip jump: {p} vs {last_sent}", flush=True)
            time.sleep(2)
            continue

    if p and p != last_sent:
        last_sent = p
        send(f"🔹 {p}")
        time.sleep(1)
        send(f"♦️ {p}")
    time.sleep(2)
