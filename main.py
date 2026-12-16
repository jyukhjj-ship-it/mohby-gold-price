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

def get_price():
    # 1 - gold-api، هذا اللي كان يشتغل دايم
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=5)
        print("gold-api:", r.status_code, flush=True)
        if r.status_code == 200:
            p = round(float(r.json()['price']), 2)
            if 3000 < p < 4000:
                return p
    except Exception as e:
        print("gold-api err:", e, flush=True)
    # 2 - goldprice، احتياط
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=5)
        print("goldprice:", r.status_code, flush=True)
        if r.status_code == 200:
            p = round(r.json()['items'][0]['curr'], 2)
            if 3000 < p < 4000:
                return p
    except Exception as e:
        print("goldprice err:", e, flush=True)
    # 3 - Yahoo سبوت، احتياط ثالث
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X", headers=HEADERS, timeout=5)
        print("yahoo:", r.status_code, flush=True)
        if r.status_code == 200:
            p = round(float(r.json()['chart']['result'][0]['meta']['regularMarketPrice']), 2)
            if 3000 < p < 4000:
                return p
    except Exception as e:
        print("yahoo err:", e, flush=True)
    return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    r = requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg}, timeout=5)
    print("send:", r.status_code, flush=True)

print("Bot started", flush=True)
while True:
    p = get_price()
    print("price:", p, flush=True)
    if p and p != last_sent:
        # اذا نقز أكثر من 5، تجاهله، هذا فيوتشر غلط
        if last_sent is not None and abs(p - last_sent) > 5.00:
            print(f"SKIP JUMP {p} vs {last_sent}", flush=True)
            time.sleep(1)
            continue
        last_sent = p
        send(f"🔹 {p}")
        time.sleep(0.3)
        send(f"♦️ {p}")
    time.sleep(1)
