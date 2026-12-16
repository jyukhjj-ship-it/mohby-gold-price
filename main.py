import os, time, requests, threading
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running - OANDA via TwelveData"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")

HEADERS = {"User-Agent": "Mozilla/5.0"}

last_price = None

def get_price():
    # 1 - TwelveData XAU/USD، مصدره OANDA، نفس TradingView
    try:
        r = requests.get("https://api.twelvedata.com/price?symbol=XAU/USD&apikey=demo", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            j = r.json()
            if 'price' in j:
                p = float(j['price'])
                if 3000 < p < 4000:
                    return round(p, 2)
    except:
        pass
    # 2 - Yahoo سبوت XAUUSD=X، مصدره OANDA بعد
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            p = r.json()['chart']['result'][0]['meta']['regularMarketPrice']
            if p and 3000 < float(p) < 4000:
                return round(float(p), 2)
    except:
        pass
    # 3 - goldprice.org سبوت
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
        if last_price is not None and abs(p - last_price) > 1.00:
            p = last_price
        else:
            last_price = p
        send(f"🔹 {round(p, 2)}")
        time.sleep(1)
        send(f"♦️ {round(p, 2)}")
    time.sleep(3)
