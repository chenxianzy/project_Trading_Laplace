from alpaca.data.live import StockDataStream
from alpaca.data.enums import DataFeed
from pymongo import MongoClient
from datetime import datetime, timezone
import certifi # <-- NEW: The digital passport

# 1. Alpaca Authentication
API_KEY = "YOUR_ALPACA_API_KEY_HERE"
SECRET_KEY = "YOUR_ALPACA_SECRET_KEY_HERE"

# 2. MongoDB Authentication
MONGO_URI = "mongodb+srv://laplace_admin:YOUR_PASSWORD_HERE@cluster0.xxxxx.mongodb.net/..."

print("🔌 Connecting to MongoDB Cloud (with SSL verification)...")

# FIX 1: We tell the client to use certifi to verify the SSL connection
client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())

db = client['laplace_db']
collection = db['market_ticks']

# Let's force a real connection test right now before we start the stream!
try:
    client.admin.command('ping')
    print("✅ Cloud Database pinged successfully! SSL Handshake passed.")
except Exception as e:
    print(f"❌ CRITICAL ERROR connecting to Database: {e}")
    exit() # Stop the program if we can't connect

stream = StockDataStream(API_KEY, SECRET_KEY, feed=DataFeed.IEX)

# 3. The Pumping Station
async def handle_trade(data):
    print(f"📡 {data.symbol} | Price: ${data.price:,.2f} | Size: {data.size}")
    
    trade_document = {
        "symbol": data.symbol,
        "price": data.price,
        "size": data.size,
        "timestamp": data.timestamp, 
        # FIX 2: Modern Python timezone-aware time
        "ingested_at": datetime.now(timezone.utc) 
    }
    
    try:
        collection.insert_one(trade_document)
    except Exception as e:
        print(f"⚠️ Database Insert Error: {e}")

# Subscribe and Run
print("🚀 Project Laplace: F1 Telemetry pipeline is LIVE. Pumping to Cloud...")
stream.subscribe_trades(handle_trade, "NVDA", "TSLA", "AAPL", "SPY")
stream.run()