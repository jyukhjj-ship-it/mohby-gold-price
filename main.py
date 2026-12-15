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

print(f"BOT_TOKEN exists: {bool(BOT_TOKEN)}", flush=True)
print(f"CHANNEL_ID: {CHANNEL_ID}", flush=True)

def get_price():
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", timeout=10)
        print(f"goldprice status: {r.status_code}", flush=True)
        data = r.json()
        ounce = data['items'][0]['curr']
        return round(ounce, 2)
    except Exception as e:
        print(f"error get_price: {e}", flush=True)
        return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    res = requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg})
    print(f"send status: {res.status_code} - {res.text[:200]}", flush=True)
    return res

print("Bot started", flush=True)
# رسالة تجريبية عشان نتأكد
send("✅ البوت اشتغل - تجربة")

while True:
    p = get_price()
    print(f"price: {p}", flush=True)
    if p:
        send(f"🔹 {p}\n♦️ {round(p*0.999, 2)}")
    time.sleep(30)
