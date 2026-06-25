# Nara API Reference

The `NaraAPI` class provides a pythonic interface to the Nara Baby app's internal Firebase backend. All tracked activities are synced securely and instantly show up in the mobile app.

---

## 🚀 Getting Started

### Initialization

```python
from nara import NaraAPI

# Initializes the client, authenticates with Firebase, and automatically discovers 
# the user's family key and primary child key.
api = NaraAPI(email="your_email@domain.com", password="your_password")
```

### Fetching Data

```python
tracks = api.get_data()
# Returns:
# {
#   "-OvkXYZ...": {"type": "FEED", "beginDt": 1684323456789, ...},
#   ...
# }
```

### Real-Time Streaming (SSE)

You can listen for real-time updates directly from the Firebase backend. This acts like a WebSocket connection but operates over standard HTTP (Server-Sent Events) to push JSON payloads to your script the instant an activity is logged or updated. 

This method will block the current thread indefinitely. It only streams **new** events from the moment it connects, avoiding downloading your historical timeline.

```python
def on_new_event(activity):
    print(f"New {activity['type']} activity logged!")
    print(activity)

# Connects to the stream and waits for push events
api.stream_activities(on_new_event)
```

---

## 📖 Global Activity Parameters

All `log_*` functions accept the following optional keyword arguments (`**kwargs`):

| Parameter | Type | Description |
|-----------|------|-------------|
| `begin_dt` | `int` | A unix timestamp in milliseconds indicating when the activity started. Defaults to the current time if omitted. |
| `end_dt` | `int` | A unix timestamp in milliseconds indicating when the activity ended. |
| `track_id` | `str` | If you wish to **edit** an existing activity, provide its original 16-character track ID. If omitted, a new activity is created. |
| `note` | `str` | A text string that attaches a custom journal note/description to the activity. |

**Example (Editing and Notes):**
```python
# Create a new diaper change, with a note, retroactively for 10 mins ago
old_time = int((time.time() - 600) * 1000)
track_id = api.log_diaper(pee=True, poop=False, note="Just a quick pee", begin_dt=old_time)

# Edit the exact same diaper change to add a poop record!
api.log_diaper(pee=True, poop=True, track_id=track_id, note="Actually it was a poop!")
```

---

## 🍼 Feeding

### Breast Feeds (Manual Logging)

Log a manual breast feed session without needing to use a timer.

**Method:** `log_breast_feed(side="LEFT", duration_minutes=0, begin_dt=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `side` | `str` | The side nursed on ("LEFT", "RIGHT", or "BOTH"). Defaults to "LEFT". |
| `duration_minutes` | `float` | The duration of the feed in minutes. |

**Example:**
```python
api.log_breast_feed(side="RIGHT", duration_minutes=15)
```

### Breast Feeds (Live Stateful Timers)

If you are building an integration (like Home Assistant) and want the official Nara Baby app to show an actively ticking stopwatch on the user's phone, use the stateful timer methods. These methods push directly to Firebase and synchronize the UI live.

**Methods:**
- `start_breast_feed(side="LEFT")` -> Returns a `track_id`
- `pause_breast_feed(track_id)`
- `resume_breast_feed(track_id, side="RIGHT")`
- `stop_breast_feed(track_id)`

**Example:**
```python
# Starts a feed on the LEFT breast and makes the app UI tick
track_id = api.start_breast_feed(side="LEFT")

time.sleep(600)

# Pauses the timer and saves the elapsed 10 minutes to the left breast
api.pause_breast_feed(track_id)

time.sleep(300)

# Resumes the timer on the RIGHT breast! The app UI will show right breast ticking.
api.resume_breast_feed(track_id, side="RIGHT")

time.sleep(300)

# Finalizes the track and stops all timers.
api.stop_breast_feed(track_id)
```

### Bottle Feeds

Log a bottle feed of either formula or breast milk.

**Method:** `log_bottle_feed(breast_milk=True, volume_floz=0, formula_name=None, begin_dt=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `breast_milk` | `bool` | Set to `True` for pumped breast milk, `False` for formula. (Default: `True`) |
| `volume_floz` | `float` | The volume consumed in fluid ounces. (Default: `0`) |
| `formula_name` | `str` | The name or brand of the formula (e.g. "Similac"). Only used if `breast_milk` is `False`. |

**Example:**
```python
# 4.5 oz of Formula
api.log_bottle_feed(breast_milk=False, volume_floz=4.5, formula_name="Enfamil Gentlease")
```

### Solid Feeds

Log a meal of solid foods. The best way to log the actual food eaten is to use the `note` keyword argument.

**Method:** `log_solid_feed(begin_dt=None, **kwargs)`

**Example:**
```python
api.log_solid_feed(note="Avocado mash and sweet potatoes")
```

### Combo Feeds

Log a feed that includes both direct nursing and a bottle supplement.

**Method:** `log_combo_feed(breast_side="LEFT", breast_duration_ms=0, volume_floz=0, breast_milk=True, formula_name=None, begin_dt=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `breast_side` | `str` | The side nursed on ("LEFT", "RIGHT", or "BOTH"). (Default: "LEFT") |
| `breast_duration_ms` | `int` | Duration spent nursing in milliseconds. |
| `volume_floz` | `float` | The volume of the bottle supplement in fluid ounces. |
| `breast_milk` | `bool` | `True` if the supplement was breast milk, `False` for formula. |

**Example:**
```python
# Nursed on the right for 10 mins, then supplemented with 2oz formula
api.log_combo_feed(
    breast_side="RIGHT", 
    breast_duration_ms=600000, 
    volume_floz=2.0, 
    breast_milk=False, 
    formula_name="Similac"
)
```



## 😴 Sleep

### Manual Sleep Logging

**Method:** `log_sleep(begin_dt, end_dt, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `begin_dt` | `int` | Required. Start timestamp in ms. |
| `end_dt` | `int` | Required. End timestamp in ms. |

**Example:**
```python
# Log a 2 hour nap that just ended
now = int(time.time() * 1000)
two_hours_ago = now - (7200 * 1000)
api.log_sleep(begin_dt=two_hours_ago, end_dt=now, note="Great nap!")
```

### Sleep Timers (Live Stateful)

Start an actively ticking sleep timer on the user's phone.

**Methods:** 
- `start_sleep()` -> Returns a `track_id`
- `stop_sleep(track_id)`

**Example:**
```python
track_id = api.start_sleep()
time.sleep(3600)
api.stop_sleep(track_id)
```

---

## 💩 Diaper Changes

Log a diaper change, including details about the contents.

**Method:** `log_diaper(pee=True, poop=False, dry=False, rash=False, blowout=False, color=None, texture=None, begin_dt=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `pee` | `bool` | `True` if wet diaper. (Default: `True`) |
| `poop` | `bool` | `True` if dirty diaper. (Default: `False`) |
| `dry` | `bool` | `True` if completely dry. |
| `rash` | `bool` | `True` if diaper rash is present. |
| `blowout` | `bool` | `True` if there was a blowout. |
| `color` | `str` | The color of the poop. Valid options: "BLACK", "BROWN", "GRAY", "GREEN", "RED", "YELLOW". |
| `texture` | `str` | The texture of the poop. Valid options: "MUCOUS", "MUSH", "PEBBLE", "RUN", "SOLID". |

**Example:**
```python
api.log_diaper(pee=True, poop=True, blowout=True, color="Yellow", texture="Seedy")
```

---

## 🍼 Pumping

### Manual Pump Logging

**Method:** `log_pump(begin_dt, end_dt, left_vol_floz=None, right_vol_floz=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `left_vol_floz` | `float` | Volume pumped from the left breast in fluid ounces. |
| `right_vol_floz` | `float` | Volume pumped from the right breast in fluid ounces. |

**Example:**
```python
api.log_pump(begin_dt=start_ms, end_dt=end_ms, left_vol_floz=2.5, right_vol_floz=3.0)
```

### Pump Timers (Live Stateful)

Start an actively ticking breast pump timer on the user's phone.

**Methods:** 
- `start_pump(side="LEFT")` -> Returns a `track_id`
- `pause_pump(track_id)`
- `resume_pump(track_id, side="RIGHT")`
- `stop_pump(track_id, left_vol_floz=0, right_vol_floz=0)`

**Example:**
```python
track_id = api.start_pump(side="LEFT")
time.sleep(600)
api.resume_pump(track_id, side="RIGHT")
time.sleep(600)
api.stop_pump(track_id, left_vol_floz=2.5, right_vol_floz=3.0)
```

---

## 📏 Health & Growth

### Growth

Log physical dimensions to update growth percentiles.

**Method:** `log_growth(weight_lb=None, height_in=None, head_in=None, begin_dt=None)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `weight_lb` | `float` | Weight in pounds. |
| `height_in` | `float` | Height or length in inches. |
| `head_in` | `float` | Head circumference in inches. |

**Example:**
```python
api.log_growth(weight_lb=14.25, height_in=24.5, head_in=15.0)
```

### Health & Medicine

Log medicine doses or temperature readings.

**Method:** `log_health(medicine_name=None, temp_f=None, begin_dt=None)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `medicine_name` | `str` | The name of the medication given (e.g. "Tylenol"). |
| `temp_f` | `float` | Temperature reading in Fahrenheit. |

**Example:**
```python
api.log_health(medicine_name="Motrin", temp_f=101.2)
```

### Medical Appointments

**Method:** `log_medical_appointment(doctor_name=None, begin_dt=None, **kwargs)`

**Example:**
```python
api.log_medical_appointment(doctor_name="Dr. Smith", note="2 Month checkup")
```

### Vaccines

**Method:** `log_vaccine(vaccine_name, begin_dt=None, **kwargs)`

**Example:**
```python
api.log_vaccine("Hepatitis B")
```

---

## 🎯 Activities & Routines

### Routines

Log recurring activities like baths or tummy time.

**Method:** `log_routine(routine_name, begin_dt=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `routine_name` | `str` | Name of the routine. Valid options: "BATH", "NAILTRIM", "OUTDOOR", "PLAY", "READ", "TUMMYTIME", "VITAMIN". |

**Example:**
```python
api.log_routine("Bath", note="Used new lavender soap")
```

### Milestones

Log developmental milestones.

**Method:** `log_milestone(milestone_name, begin_dt=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `milestone_name` | `str` | Description of the milestone (e.g. "First Steps", "Rolled Over"). |

**Example:**
```python
api.log_milestone("First Words", note="Said 'Dada'!")
```

---

## 📝 Journal Notes

Log a standalone text entry into the timeline without tying it to a specific activity.

**Method:** `log_note(text, begin_dt=None, **kwargs)`

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | The body of the journal entry. |

**Example:**
```python
api.log_note("Today was a really tough day with teething.")
```

---

## 📈 Trends Helper

A standalone `trends.py` script is included in the repository to calculate 1-day, 7-day, and 14-day trends. It exactly mimics the internal metrics shown on the Nara Baby app's Trends page, including daytime/nighttime boundaries and gap averages (like wake windows).

### Running the Script

You can execute it directly from the terminal to print a formatted console report of your trends:
```bash
python3 trends.py
```

### Importing into your Project

The `TrendsHelper` class is designed to be easily imported into other Python modules (such as a Home Assistant custom component) to feed data into your dashboards.

```python
from trends import TrendsHelper

helper = TrendsHelper(email="your_email@domain.com", password="your_password")
trends_data = helper.get_trends()

# Example: Access the last 24 hours of data
last_24_hours = trends_data["1_day"]
total_pee = last_24_hours["diaper"]["pee"]
avg_wake_window_ms = sum(last_24_hours["sleep"]["wake_windows"]) / len(last_24_hours["sleep"]["wake_windows"])

# Example: Print the formatted report in metric (mL) instead of fluid ounces
helper.print_report(metric=True)
```
