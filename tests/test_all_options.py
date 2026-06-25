import time
import os
import sys

# Add the parent directory to the python path to import nara
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nara import NaraAPI

def run_comprehensive_test():
    email = os.environ.get("NARA_EMAIL", "your_email@domain.com")
    password = os.environ.get("NARA_PASSWORD", "your_password")
    if email == "your_email@domain.com":
        print("Please set NARA_EMAIL and NARA_PASSWORD environment variables.")
        sys.exit(1)
        
    api = NaraAPI(email=email, password=password)
    
    print("--- Starting API Tests ---")
    
    # 1. Test Diaper with valid options
    print("1. Testing Diaper (Valid options)")
    for color in ["BLACK", "BROWN", "GRAY", "GREEN", "RED", "YELLOW"]:
        for texture in ["MUCOUS", "MUSH", "PEBBLE", "RUN", "SOLID"]:
            try:
                track_id = api.log_diaper(pee=True, poop=True, color=color, texture=texture)
                print(f"  [SUCCESS] Logged diaper with color={color}, texture={texture} (ID: {track_id})")
            except Exception as e:
                print(f"  [ERROR] Failed to log diaper color={color}, texture={texture}: {e}")
                
    # 2. Test Diaper with invalid options (Should raise ValueError)
    print("2. Testing Diaper (Invalid options)")
    try:
        api.log_diaper(poop=True, color="WHITE")
        print("  [ERROR] Invalid color 'WHITE' did not raise ValueError!")
    except ValueError as e:
        print(f"  [SUCCESS] Invalid color correctly raised: {e}")
        
    try:
        api.log_diaper(poop=True, texture="MECONIUM")
        print("  [ERROR] Invalid texture 'MECONIUM' did not raise ValueError!")
    except ValueError as e:
        print(f"  [SUCCESS] Invalid texture correctly raised: {e}")
        
    # 3. Test Breast Feed (without start/stop, just duration)
    print("3. Testing Breast Feed (Duration-based)")
    for side in ["LEFT", "RIGHT", "BOTH"]:
        try:
            track_id = api.log_breast_feed(side=side, duration_minutes=15)
            print(f"  [SUCCESS] Logged breast feed side={side} (ID: {track_id})")
        except Exception as e:
            print(f"  [ERROR] Failed to log breast feed side={side}: {e}")
            
    # 4. Test Combo Feed
    print("4. Testing Combo Feed")
    try:
        track_id = api.log_combo_feed(breast_side="BOTH", breast_duration_ms=600000, volume_floz=2.0)
        print(f"  [SUCCESS] Logged combo feed (ID: {track_id})")
    except Exception as e:
        print(f"  [ERROR] Failed to log combo feed: {e}")
        
    # 5. Test Routine
    print("5. Testing Routine")
    try:
        track_id = api.log_routine(routine_name="BATH")
        print(f"  [SUCCESS] Logged routine 'BATH' (ID: {track_id})")
    except Exception as e:
        print(f"  [ERROR] Failed to log routine: {e}")
        
    try:
        api.log_routine(routine_name="INVALID_ROUTINE")
        print("  [ERROR] Invalid routine 'INVALID_ROUTINE' did not raise ValueError!")
    except ValueError as e:
        print(f"  [SUCCESS] Invalid routine correctly raised: {e}")
        
    # 6. Test Sleep
    print("6. Testing Sleep")
    try:
        now = int(time.time() * 1000)
        begin_dt = now - 3600000 # 1 hour ago
        track_id = api.log_sleep(begin_dt=begin_dt, end_dt=now)
        print(f"  [SUCCESS] Logged sleep (ID: {track_id})")
    except Exception as e:
        print(f"  [ERROR] Failed to log sleep: {e}")

    print("--- Tests Complete ---")

if __name__ == "__main__":
    run_comprehensive_test()
