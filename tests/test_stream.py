import os
import sys
import threading
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nara import NaraAPI

email = os.environ.get("NARA_EMAIL", "your_email@domain.com")
password = os.environ.get("NARA_PASSWORD", "your_password")
if email == "your_email@domain.com":
    print("Please set NARA_EMAIL and NARA_PASSWORD environment variables.")
    sys.exit(1)

api = NaraAPI(email=email, password=password)

def on_activity(activity):
    print(f"\n[STREAM] Received {activity.get('type')} event at {activity.get('beginDt')}")
    print(f"  Data: {activity}")

def run_stream():
    print("Starting stream listener...")
    try:
        api.stream_activities(on_activity)
    except Exception as e:
        print("Stream ended or failed:", e)

# Start stream in background thread
t = threading.Thread(target=run_stream, daemon=True)
t.start()

print("Waiting 3 seconds for stream to connect...")
time.sleep(3)

print("Triggering a new sleep log to test the stream...")
now = int(time.time() * 1000)
api.log_sleep(begin_dt=now, end_dt=now+60000)

print("Waiting 3 seconds to ensure stream caught it...")
time.sleep(3)
print("Done!")
