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

# ============ اوقات السوق - شتوي وصيفي تلقائي ============
NY_TZ = ZoneInfo("America/New_York")  # هذي تقلب EST / EDT لحالها

def is_market_open():
    # سوق الذهب: يفتح الاحد 6 المسا بتوقيت نيويورك، ويسكر الجمعة 5 العصر بتوقيت نيويورك
    now_ny = datetime.now(NY_TZ)
    wd = now_ny.weekday()  # الاثنين=0 ... الاحد=6

    if wd == 5:  # السبت = مسكر كله
        return False
    if wd == 6:  # الاحد
        if now_ny.hour < 18:
            return False
        return True
    if wd == 4:  # الجمعة
        if now_ny.hour >= 17:
            return False
        return True
    # الاثنين للخميس فاتح
    return True

# ============ ارسال ============
last_sent = None
last_ws_time = time.time()
market_closed_sent = False

def send_one(msg):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": CHANNEL_ID, "text": msg}, timeout=5)
    except Exception as e:
        print(f"Send error: {e}", flush=True)

def send_price(p):
    global last_sent, market_closed_sent
    if p is None:
        return

    # 1 - اذا السوق مسكر، لا ترسل سعر ابدا
    if not is_market_open():
        if not market_closed_sent:
            market_closed_sent = True
            print("Market CLOSED - send once", flush=True)
            send_one("👑 السوق مسكر الحين\nسوق الذهب سكر، نرجع نرسل مع الافتتاح\nريمي معكم")
        return

    # السوق فتح من جديد، نصفر التنبيه
    market_closed_sent = False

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
    # اذا WebSocket ما جاب سعر 10 ثواني، جيب من REST
    while True:
        time.sleep(5)
        # لا تجيب سعر والسوق مسكر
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
            # اذا السوق مسكر، لا تتصل، انتظر 60 ثانية وجرب
            if not is_market_open():
                print("Market closed, WS waiting...", flush=True)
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
                # اذا سكر السوق وانت متصل، اطلع من اللوب وارجع للانتظار
                if not is_market_open():
                    print("Market just closed, disconnect WS", flush=True)
                    try:
                        ws.close()
                    except:
                        pass
                    break

                msg = ws.recv()
                # رد على ping
                if "~m~" in msg and "ping" in msg.lower():
                    ws.send(msg)
                    continue
                # دور على سعر lp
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
# عشان Render ما ينام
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

# ابقي شغال
while True:
    time.sleep(60)
