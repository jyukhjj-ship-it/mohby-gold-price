import os, time, requests, threading
from flask import Flask

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot SPOT FAST CORRECT"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")
HEADERS = {"User-Agent": "Mozilla/5.0"}

last_sent = None

def get_price():
    # سبوت فقط، مو فيوتشر، مو PAXG
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            p = round(float(r.json()['chart']['result'][0]['meta']['regularMarketPrice']), 2)
            if 3000 < p < 4000:
                return p
    except: pass
    return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg}, timeout=5)

print("Bot SPOT started", flush=True)
while True:
    p = get_price()
    if p and p != last_sent:
        # اذا نقز أكثر من 5 دولار مرة واحدة، لا ترسله، هذا فيوتشر غلط
        if last_sent is not None and abs(p - last_sent) > 5.00:
            print(f"SKIP JUMP {p} vs {last_sent}", flush=True)
            time.sleep(1)
            continue
        last_sent = p
        send(f"🔹 {p}")
        time.sleep(0.3)
        send(f"♦️ {p}")
    time.sleep(1)
