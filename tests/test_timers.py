import os
import sys
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nara import NaraAPI

email = os.environ.get("NARA_EMAIL", "cooljfo@gmail.com")
password = os.environ.get("NARA_PASSWORD", "oIO$m0dbEi8$8JD")
api = NaraAPI(email=email, password=password)

# 1. Breast Feed Timer
print("\n--- Testing Breast Feed Timer ---")
feed_id = api.start_breast_feed(side="LEFT")
print(f"Started Feed (ID: {feed_id})")
time.sleep(1)
api.resume_breast_feed(feed_id, side="RIGHT")
print("Switched to RIGHT")
time.sleep(1)
api.stop_breast_feed(feed_id)
print("Stopped Feed")

# 2. Pump Timer
print("\n--- Testing Pump Timer ---")
pump_id = api.start_pump(side="LEFT")
print(f"Started Pump (ID: {pump_id})")
time.sleep(1)
api.resume_pump(pump_id, side="RIGHT")
print("Switched to RIGHT")
time.sleep(1)
api.stop_pump(pump_id, left_vol_floz=2.5, right_vol_floz=3.0)
print("Stopped Pump (2.5oz L, 3.0oz R)")

# 3. Sleep Timer
print("\n--- Testing Sleep Timer ---")
sleep_id = api.start_sleep()
print(f"Started Sleep (ID: {sleep_id})")
time.sleep(1)
api.stop_sleep(sleep_id)
print("Stopped Sleep")

print("\nAll timer tests completed successfully!")
