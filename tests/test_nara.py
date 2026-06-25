import time
import os
import sys
from nara import NaraAPI

def run_all_tests():
    print("Initializing Nara API and Authenticating...")
    # NOTE: Using the provided test account
    email = os.environ.get("NARA_EMAIL", "your_email@domain.com")
    password = os.environ.get("NARA_PASSWORD", "your_password")
    if email == "your_email@domain.com":
        print("Please set NARA_EMAIL and NARA_PASSWORD environment variables.")
        sys.exit(1)
        
    api = NaraAPI(email=email, password=password)
    print("Authentication successful!\n")
    
    # Helper for backdating activities so we don't spam the present time too much
    now = int(time.time() * 1000)
    def minutes_ago(mins):
        return now - (mins * 60000)

    print("--- Testing Diaper Changes ---")
    track_id = api.log_diaper(
        pee=True, 
        poop=True, 
        dry=False, 
        rash=True, 
        blowout=True, 
        color="Yellow", 
        texture="Seedy", 
        begin_dt=minutes_ago(120),
        note="Massive blowout test!"
    )
    # Test editing the same diaper change
    api.log_diaper(
        pee=True, poop=True, blowout=True, color="Brown", texture="Solid",
        track_id=track_id, note="Edited: it was actually brown and solid."
    )

    print("\n--- Testing Feeding ---")
    # 1. Breast milk bottle
    api.log_bottle_feed(breast_milk=True, volume_floz=4.5, begin_dt=minutes_ago(110))
    # 2. Formula bottle
    api.log_bottle_feed(breast_milk=False, volume_floz=5.0, formula_name="Similac", begin_dt=minutes_ago(100), note="Formula test")
    # 3. Solid feed
    api.log_solid_feed(begin_dt=minutes_ago(90), note="Avocado mash and sweet potatoes")
    # 4. Combo feed (Breast + Formula bottle)
    api.log_combo_feed(breast_side="LEFT", breast_duration_ms=600000, volume_floz=2.0, breast_milk=False, formula_name="Enfamil", begin_dt=minutes_ago(80))
    # 5. Manual breast feed
    api.log_breast_feed(side="BOTH", duration_minutes=15.5, begin_dt=minutes_ago(70), note="Manual breast feed log")

    print("\n--- Testing Sleep ---")
    # Manual sleep log
    api.log_sleep(begin_dt=minutes_ago(240), end_dt=minutes_ago(180), note="Great 1 hour nap!")

    print("\n--- Testing Pumping ---")
    # Manual pump log
    api.log_pump(begin_dt=minutes_ago(60), end_dt=minutes_ago(45), left_vol_floz=2.5, right_vol_floz=3.0, note="Good session")

    print("\n--- Testing Health & Growth ---")
    api.log_growth(weight_lb=14.25, height_in=24.5, head_in=15.0, begin_dt=minutes_ago(40))
    api.log_health(medicine_name="Tylenol", temp_f=101.2, begin_dt=minutes_ago(35))
    api.log_medical_appointment(doctor_name="Dr. Smith", begin_dt=minutes_ago(30), note="2 Month Checkup")
    api.log_vaccine(vaccine_name="Hepatitis B", begin_dt=minutes_ago(25))

    print("\n--- Testing Routines & Milestones ---")
    api.log_routine(routine_name="Bath", begin_dt=minutes_ago(20), note="Used lavender soap")
    api.log_milestone(milestone_name="First Steps", begin_dt=minutes_ago(15), note="Took 2 steps!")

    print("\n--- Testing Standalone Journal Notes ---")
    api.log_note("Today was a really wonderful day with the baby. Just wanted to log this memory!", begin_dt=minutes_ago(10))

    print("\n--- Testing Timers ---")
    # Breast feed timer
    print("Starting feed timer...")
    api.start_feed(side="RIGHT")
    time.sleep(2)  # Wait 2 seconds
    api.stop_feed()
    
    # Sleep timer
    print("Starting sleep timer...")
    api.start_sleep()
    time.sleep(2)
    api.stop_sleep()
    
    # Pump timer
    print("Starting pump timer...")
    api.start_pump()
    time.sleep(2)
    api.stop_pump(left_vol_floz=1.0, right_vol_floz=1.5)

    print("\n--- Fetching Data ---")
    data = api.get_data()
    print(f"Successfully retrieved {len(data)} total tracks from the backend.")
    print("\nALL TESTS COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    run_all_tests()
