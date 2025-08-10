import os
import time
import hmac
import hashlib
from flask import Flask, request, jsonify
from adapters import moomoo

app = Flask(__name__)

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
KILL_SWITCH = os.getenv("KILL_SWITCH", "false").lower() == "true"
MAX_QTY = float(os.getenv("MAX_QTY", "10"))

recent = set()

def verify_signature(payload, signature):
    if not WEBHOOK_SECRET:
        return True
    computed = hmac.new(WEBHOOK_SECRET.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, signature)

@app.route("/webhook", methods=["POST"])
def webhook():
    if KILL_SWITCH:
        return jsonify({"error": "kill switch enabled"}), 503

    signature = request.headers.get("X-BH-Signature", "")
    payload = request.data
    if not verify_signature(payload, signature):
        return jsonify({"error": "invalid signature"}), 401

    data = request.json
    text = (data.get("message") or data.get("text") or "").upper()
    if "BHSIGNAL" not in text:
        return jsonify({"error": "unrecognized payload"}), 400

    bar_time = data.get("time", int(time.time()))
    if bar_time in recent:
        return jsonify({"ok": "duplicate"}), 200
    recent.add(bar_time)
    # cleanup old timestamps
    if len(recent) > 1000:
        recent.clear()

    parts = text.split("|")
    cmd = parts[1] if len(parts) > 1 else ""
    side = None
    if len(parts) > 2:
        if parts[2] == "LONG":
            side = "buy"
        elif parts[2] == "SHORT":
            side = "sell"

    symbol = os.getenv("DEFAULT_SYMBOL", "BTCUSD")
    qty = float(os.getenv("DEFAULT_QTY", "0.001"))

    for p in parts[3:]:
        if p.startswith("SYMBOL:"):
            symbol = p.split(":")[1]
        if p.startswith("QTY:"):
            try:
                qty = float(p.split(":")[1])
            except:
                pass

    if side is None:
        return jsonify({"error": "unknown side"}), 400
    if qty > MAX_QTY:
        return jsonify({"error": "qty too large"}), 400

    # Place order through Moomoo adapter
    try:
        order = moomoo.place_order(symbol=symbol, side=side, qty=qty)
        return jsonify({"ok": True, "order": order}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/pause", methods=["POST"])
def pause():
    global KILL_SWITCH
    KILL_SWITCH = True
    return jsonify({"ok": True, "paused": True})

if __name__ == "__main__":
    port = int(os.getenv("PORT", 3000))
    app.run(host="0.0.0.0", port=port)
