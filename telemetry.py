import asyncio
import websockets
import json

# Binance WebSocket URL (Free, no API key needed for public data)
BINANCE_WS_URL = "wss://stream.binance.com:9443/ws"

async def laplace_telemetry():
    # 1. Prepare the subscription message (Tell Binance what we want)
    # We are asking for real-time trades for BTC, ETH, and BNB
    subscribe_msg = {
        "method": "SUBSCRIBE",
        "params": [
            "btcusdt@trade",
            "ethusdt@trade",
            "bnbusdt@trade"
        ],
        "id": 1
    }

    print("🚀 Project Laplace: Booting up Telemetry System...")
    
    # 2. Open the WebSocket connection
    async with websockets.connect(BINANCE_WS_URL) as websocket:
        print("🟢 Connected to Binance Exchange. Sending subscription request...")
        
        # Send our request in JSON format
        await websocket.send(json.dumps(subscribe_msg))
        
        # 3. The Event Loop (Listen continuously)
        while True:
            try:
                # Wait for the server to push data to us
                response = await websocket.recv()
                data = json.loads(response)
                
                # Filter out the initial confirmation message to only show trades
                if 'e' in data and data['e'] == 'trade':
                    symbol = data['s']         # s = Symbol (e.g., BTCUSDT)
                    price = float(data['p'])   # p = Price
                    
                    # Print the data to the console
                    print(f"📡 [DATA] {symbol} | Price: ${price:,.2f}")
                    
            except websockets.ConnectionClosed:
                print("🔴 Connection closed by the server.")
                break
            except Exception as e:
                print(f"⚠️ Error: {e}")
                break

if __name__ == "__main__":
    # Start the asynchronous event loop
    try:
        asyncio.run(laplace_telemetry())
    except KeyboardInterrupt:
        print("\n🛑 Telemetry System shut down manually.")