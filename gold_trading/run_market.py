import os
import time

print("========================================")
print("   GOLDSIM: LIVE DEMO MARKET TICKER     ")
print("========================================")
print("Leave this script running in the background during your presentation!")
print("It will magically update the gold price every 5 seconds, causing")
print("your portfolio charts to animate and update in real-time.")
print("Press Ctrl+C to stop.\n")

if not os.path.exists("manage.py"):
    print("Error: manage.py not found. Please run this script from the project root.")
    exit(1)

try:
    while True:
        os.system("python manage.py fetch_prices")
        time.sleep(5)
except KeyboardInterrupt:
    print("\nMarket Ticker Stopped.")
