import os
import time
import json
import random
import string
import re
import threading
import requests
from flask import Flask
import websocket
from datetime import datetime
from zoneinfo import ZoneInfo

# ============ الاعدادات ============
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@mohby_gold_price")
HEADERS = {"User-Agent": "Mozilla/5.0"}

# ============ ويب سيرفر عشان Render ما ينام ============
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot OANDA WebSocket FINAL - Running"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

# ============ سوق الذهب - يسكر معه ويفتح معه ============
NY_TZ = ZoneInfo("America/New_York")  # شتوي EST وصيفي EDT لحاله

def is_market_open():
    now_ny = datetime.now(NY_TZ)
    wd = now_ny.weekday()  # الاثنين=0 ... الجمعة=4 ... السبت=5 ... الاحد=6
    # سبت مسكر
    if wd == 5:
        return False
    # احد: يفتح 6 المسا نيويورك = الاثنين 2 الفجر مكة شتوي
    if wd == 6:
        return now_ny.hour >= 18
    # جمعة: يسكر 5 العصر نيويورك = السبت 1 الفجر مكة شتوي
    if wd == 4:
        return now_ny.hour < 17
    # الاثنين للخميس: يسكر ساعة الصيانة 5-6 المسا نيويورك = 1-2 الفجر مكة
    if now_ny.hour == 17:
        return False
    return True

# ============ ارسال - نفس وزنتك بالضبط ============
last_sent = None
last_ws_time = time.time()

def send_one(msg):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg}, timeout=5)
    except Exception as e:
        print(f"Send error: {e}", flush=True)

def send_price(p):
    global last_sent
    if p is None:
        return
    # بس هذا السطر الجديد - اذا السوق مسكر لا ترسل
    if not is_market_open():
        return
    if p == last_sent:
        return
    # اذا نقز اكثر من 5 دولار مرة واحدة، تجاهله - هذا سعر غلط
    if last_sent is not None and abs(p - last_sent) > 5.00:
        print(f"SKIP JUMP {p} vs {last_sent}", flush=True)
        return
    last_sent = p
    print(f"SEND: {p}", flush=True)
    t1 = threading.Thread(target=send_one, args=(f"🔹 {p}",))
    t2 = threading.Thread(target=send_one, args=(f"♦️ {p}",))
    t1.start()
    t2.start()
    t1.join()
    t2.join()

# ============ مصدر احتياطي REST اذا WebSocket وقف ============
def get_fallback_price():
    # 1 - gold-api
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", headers=HEADERS, timeout=4)
        if r.status_code == 200:
            p = round(float(r.json()['price']), 2)
            if 3000 < p < 4000:
                return p
    except:
        pass
    # 2 - goldprice
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers=HEADERS, timeout=4)
        if r.status_code == 200:
            p = round(r.json()['items'][0]['curr'], 2)
            if 3000 < p < 4000:
                return p
    except:
        pass
    return None

def fallback_loop():
    while True:
        time.sleep(5)
        if not is_market_open():
            continue
        if time.time() - last_ws_time > 10:
            p = get_fallback_price()
            if p:
                print(f"FALLBACK: {p}", flush=True)
                send_price(p)

threading.Thread(target=fallback_loop, daemon=True).start()

# ============ WebSocket TradingView OANDA - المصدر الاساسي ============
def run_ws():
    global last_ws_time
    while True:
        try:
            if not is_market_open():
                time.sleep(60)
                continue
            print("Connecting WS...", flush=True)
            ws = websocket.create_connection(
                "wss://data.tradingview.com/socket.io/websocket",
                timeout=10
            )
            session = "qs_" + ''.join(random.choices(string.ascii_letters + string.digits, k=12))
            chart = "chart_" + ''.join(random.choices(string.ascii_letters + string.digits, k=12))

            def send_ws(msg):
                ws.send(f"~m~{len(msg)}~m~{msg}")

            send_ws(json.dumps({"m": "set_auth_token", "p": ["unauthorized_user_token"]}))
            send_ws(json.dumps({"m": "chart_create_session", "p": [chart, ""]}))
            send_ws(json.dumps({"m": "quote_create_session", "p": [session]}))
            send_ws(json.dumps({"m": "quote_add_symbols", "p": [session, "OANDA:XAUUSD"]}))
            print("WS Connected OANDA", flush=True)

            while True:
                if not is_market_open():
                    try: ws.close()
                    except: pass
                    break
                msg = ws.recv()
                if "~m~" in msg and "ping" in msg.lower():
                    ws.send(msg)
                    continue
                if "OANDA:XAUUSD" in msg or '"lp":' in msg:
                    m = re.search(r'"lp":([\d.]+)', msg)
                    if m:
                        p = round(float(m.group(1)), 2)
                        if 3000 < p < 4000:
                            last_ws_time = time.time()
                            send_price(p)
        except Exception as e:
            print(f"WS reconnect: {e}", flush=True)
            time.sleep(2)

threading.Thread(target=run_ws, daemon=True).start()

print("Bot FINAL WS started", flush=True)

def keep_alive():
    import os
    url = os.getenv("RENDER_EXTERNAL_URL", "")
    if url:
        while True:
            try:
                requests.get(url, timeout=5)
                print("Keep alive ping", flush=True)
            except:
                pass
            time.sleep(240)

threading.Thread(target=keep_alive, daemon=True).start()

while True:
    time.sleep(60)
