import os, time, requests

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")

def get_price():
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", timeout=10)
        data = r.json()
        ounce = data['items'][0]['curr']
        gram = ounce / 31.1035
        return round(gram, 2)
    except Exception as e:
        print("error", e)
        return None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg})

print("Bot started")
while True:
    p = get_price()
    if p:
        send(f"🔹 {p}\n♦️ {round(p*0.999, 2)}")
    time.sleep(60)
