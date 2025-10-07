import os
import requests
from flask import Flask, request, Response
from mangum import Mangum

app = Flask(__name__)

# -------------------- ENV --------------------
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
WHATSAPP_PHONE_ID = os.getenv("WHATSAPP_PHONE_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "realestatebot2025")

# -------------------- HELPERS --------------------
def send_whatsapp_text(to: str, message: str):
    url = f"https://graph.facebook.com/v20.0/{WHATSAPP_PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message}
    }
    requests.post(url, headers=headers, json=payload)

# -------------------- WEBHOOK --------------------
@app.route("/api/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        # Meta verification
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return Response(challenge, status=200)
        return Response("Verification failed", status=403)

    if request.method == "POST":
        # Incoming messages
        data = request.get_json()
        print("Received webhook data:", data)

        try:
            entry = data.get("entry", [])[0]
            changes = entry.get("changes", [])[0]
            value = changes.get("value", {})
            messages = value.get("messages", [])

            if messages:
                user_number = messages[0]["from"]
                user_text = messages[0].get("text", {}).get("body", "")
                send_whatsapp_text(user_number, f"Echo: {user_text}")
        except Exception as e:
            print("Error:", e)

        return Response("ok", status=200)

# -------------------- VERCEL HANDLER --------------------
handler = Mangum(app)
