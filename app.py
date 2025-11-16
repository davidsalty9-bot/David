from flask import Flask, jsonify, render_template_string
import requests
import time
from threading import Thread

app = Flask(__name__)

TOKEN_MINT = "Bonk"  # Itt átírhatod más tokenre

price_history = []

def get_price(token):
    try:
        url = f"https://price.jup.ag/v4/price?ids={token}"
        r = requests.get(url).json()
        return float(r["data"][token]["price"])
    except:
        return None

def buy_signal(prices):
    if len(prices) < 10:
        return False
    return prices[-1] < min(prices[-10:-1])

def sell_signal(prices):
    if len(prices) < 10:
        return False
    return prices[-1] > max(prices[-10:-1])

def bot_loop():
    global price_history
    while True:
        price = get_price(TOKEN_MINT)
        if price:
            price_history.append(price)
        time.sleep(5)

Thread(target=bot_loop, daemon=True).start()

@app.route("/")
def index():
    html = """
    <html>
    <head>
      <meta name="viewport" content="width=device-width, initial-scale=1"/>
      <title>Memecoin Bot</title>
      <style>
        body { font-family: Arial; padding: 20px; }
        .price { font-size: 28px; margin-top: 20px; }
        .signal { font-size: 22px; margin-top: 10px; }
      </style>
    </head>
    <body>
      <h2>📈 Memecoin Trading Bot</h2>
      <div id="price" class="price">Ár: betöltés...</div>
      <div id="signal" class="signal">Jelzés: -</div>

      <script>
        async function update() {
          const r1 = await fetch('/price');
          const data1 = await r1.json();

          document.getElementById("price").innerHTML = "Ár: " + data1.price;

          const r2 = await fetch('/signal');
          const data2 = await r2.json();

          let s = data2.signal;
          if (s === "buy") s = "Vételi jelzés 🟢";
          else if (s === "sell") s = "Eladási jelzés 🔴";
          else s = "Nincs jelzés ⚪";

          document.getElementById("signal").innerHTML = "Jelzés: " + s;
        }

        setInterval(update, 3000);
        update();
      </script>
    </body>
    </html>
    """
    return render_template_string(html)

@app.route("/price")
def price():
    price = get_price(TOKEN_MINT)
    return jsonify({"price": price})

@app.route("/signal")
def signal():
    sig = "none"
    if buy_signal(price_history):
        sig = "buy"
    elif sell_signal(price_history):
        sig = "sell"
    return jsonify({"signal": sig})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
