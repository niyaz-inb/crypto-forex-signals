
import os
import requests
from flask import Flask, request, abort

app = Flask(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
SECRET = os.getenv("WEBHOOK_SECRET")

API = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text, keyboard=None):
    data = {"chat_id": chat_id, "text": text}
    if keyboard:
        data["reply_markup"] = keyboard
    requests.post(API + "/sendMessage", json=data, timeout=15)

def menu():
    return {
        "inline_keyboard": [
            [{"text": "₿ Криптовалюты", "callback_data": "crypto"}],
            [{"text": "💱 Forex", "callback_data": "forex"}],
            [{"text": "🥇 Золото", "callback_data": "gold"}],
            [{"text": "📊 Статистика", "callback_data": "stats"}],
            [{"text": "👑 VIP подписка", "callback_data": "vip"}]
        ]
    }

@app.route("/", methods=["GET"])
def home():
    return "Crypto & Forex Signals работает!"

@app.route("/webhook", methods=["POST"])
def webhook():
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != SECRET:
        abort(403)

    update = request.get_json(silent=True) or {}

    if "message" in update:
        msg = update["message"]
        chat_id = msg["chat"]["id"]
        if msg.get("text", "").startswith("/start"):
            send(
                chat_id,
                "🚀 Crypto & Forex Signals\n\n"
                "Добро пожаловать! Выберите раздел:",
                menu()
            )

    if "callback_query" in update:
        q = update["callback_query"]
        chat_id = q["message"]["chat"]["id"]
        action = q["data"]

        requests.post(
            API + "/answerCallbackQuery",
            json={"callback_query_id": q["id"]},
            timeout=10
        )

        answers = {
            "crypto": "₿ Раздел криптовалют готовится к подключению.",
            "forex": "💱 Раздел Forex готовится к подключению.",
            "gold": "🥇 Раздел золота готовится к подключению.",
            "stats": "📊 Статистика появится после запуска сигналов.",
            "vip": "👑 VIP-подписка скоро будет доступна."
        }

        send(chat_id, answers.get(action, "Выберите раздел."), menu())

    return "OK"

if not TOKEN or not SECRET:
    print("Не заданы настройки бота.")
      print("Не заданы настройки бота.")

if TOKEN and SECRET:
    render_url = os.getenv("RENDER_EXTERNAL_URL")
    if render_url:
        try:
            response = requests.post(
                API + "/setWebhook",
                json={
                    "url": render_url.rstrip("/") + "/webhook",
                    "secret_token": SECRET
                },
                timeout=15
            )
            print("Webhook setup:", response.status_code, response.text)
        except requests.RequestException as e:
            print("Webhook setup error:", e)
