import pandas as pd
from pymongo import MongoClient
import certifi

# 1. Connect to the Data Lake
MONGO_URI = "mongodb+srv://laplace_admin:YOUR_PASSWORD_HERE@cluster0.xxxxx.mongodb.net/..."
print("🔌 Project Laplace: Connecting to Cloud Data Lake...")

client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
db = client['laplace_db']
collection = db['market_ticks']

# 2. Extract the Data (The ETL Process: Extract, Transform, Load)
print("📥 Extracting telemetry data from MongoDB...")
# We find all documents and drop the MongoDB '_id' because Pandas doesn't need it
raw_data = list(collection.find({}, {'_id': 0})) 

if len(raw_data) == 0:
    print("⚠️ Data Lake is empty! Run antenna_b.py first.")
    exit()

print(f"✅ Successfully loaded {len(raw_data)} F1 telemetry ticks.")

# 3. Load into Pandas DataFrame
df = pd.DataFrame(raw_data)

# Ensure the timestamp is an official Pandas Datetime object
df['timestamp'] = pd.to_datetime(df['timestamp'])

# 4. Transform: The Quant Pivot
# We pivot the table so 'timestamp' is the row, and 'symbol' (TSLA, AAPL) are the columns
print("🔄 Realigning timestamps (Resampling to 1-second buckets)...")
pivot_df = df.pivot_table(index='timestamp', columns='symbol', values='price')

# 🛑 THE SECRET WEAPON: Resampling
# .resample('1S') groups chaotic trades into clean 1-second intervals
# .last() takes the final price of that second
# .ffill() (Forward Fill) says: "If a stock didn't trade this exact second, just use its last known price"
clean_df = pivot_df.resample('1s').last().ffill().dropna()

# 5. The Astrometry Math (Calculate the Gravity)
# Now that the data is perfectly aligned, we calculate the percentage returns
returns = clean_df.pct_change().dropna()

# Calculate the Correlation Matrix!
correlation_matrix = returns.corr()

print("\n🌌 GALAXY GRAVITY MAP (Tick Data Correlation):")
print("-" * 50)
print(correlation_matrix.round(4)) # Round to 4 decimals for precision
print("-" * 50)