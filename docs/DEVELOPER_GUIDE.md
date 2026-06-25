# Nara Baby API Developer Guide

Welcome to the internal developer guide for the Nara Baby unofficial API wrapper. This guide explains the backend architecture of the Nara Baby app and how this Python wrapper interacts with it.

## Architecture Overview

Nara Baby uses Google's Firebase platform to power its backend, relying heavily on a combination of **Firebase Authentication**, **Cloud Functions**, and **Firebase Realtime Database (RTDB)**.

### 1. Authentication
The API uses Firebase Identity Toolkit (`identitytoolkit.googleapis.com`) to authenticate. 
When a user signs in with an email and password, Firebase issues a short-lived `idToken` and a `localId` (User UID). 
This token must be appended to all subsequent database and cloud function calls via the `auth=` query parameter or `Authorization: Bearer` header.

### 2. The Data Model
The basic entity in Nara Baby is a **Track** (Activity). Tracks belong to a **Child** and are grouped under a **Family**.
- `uid`: The user's unique ID.
- `familyKey`: A unique key representing the shared family environment.
- `childKey`: A unique key representing the baby.

### 3. Synchronizing Data
Nara Baby's backend architecture relies on two separate synchronization mechanisms:
1. **Persistent Storage (`/trackz`)**: The source of truth for all historical activities.
2. **Real-time Event Queue (`/instreamz`)**: A temporary message queue that triggers Cloud Functions to fan-out data and send real-time socket updates to other clients (e.g., your partner's phone).

### 4. Logging an Activity
When you log an activity, the payload must be pushed to *both* locations:

```python
# 1. Realtime DB - Persistent Storage
path_trackz = f"/familyz/{family_key}/trackz/{track_id}.json"
requests.put(f"https://amazing-ripple-221320.firebaseio.com{path_trackz}?auth={id_token}", json=payload)

# 2. Realtime DB - Sync Queue
sync_group = generate_id()
path_instreamz = f"/instreamz/familyz/{family_key}/trackz/{uid}/{sync_group}/value/{track_id}.json"
requests.put(f"https://amazing-ripple-221320.firebaseio.com{path_instreamz}?auth={id_token}", json=payload)
```

By pushing to `/instreamz`, Firebase triggers a backend cloud function that parses the event, updates any aggregations, and broadcasts the event to all authenticated mobile apps listening to the family node.

### 5. Fetching Historical Data
Because of the heavy reliance on Firebase listeners, fetching a raw list of historical tracks is done via a Cloud Function:
- **Endpoint**: `https://us-central1-amazing-ripple-221320.cloudfunctions.net/app`
- **Action**: `/family/trackz/sync2`

This endpoint returns a dictionary of all tracks associated with the family.

## Payload Structure

Every activity payload must contain these base properties:

```json
{
  "key": "-Ovk1234567890abcdef", 
  "type": "SLEEP",               // The trackType (e.g., FEED, DIAPER, GROW)
  "beginDt": 1684323456789,      // Timestamp in MS
  "ord": -1684323456789,         // Negative timestamp used for sorting
  "userKey": "user123",
  "createUserKey": "user123",
  "familyKey": "family123",
  "childKey": "child123",
  "tz": "US/Eastern",
  "updateDt": 1684323456789
}
```

Additional properties are added depending on the `trackType`.

## 6. Enum Validation and Data Consistency
While the backend (Firebase) accepts almost any JSON schema without strict typing, the React Native frontend performs rigorous string validation based on embedded enums. If the API sends an invalid string (e.g., an incorrect diaper color or routine name), the data is stored in the database but will silently fail to render in the mobile app.

To prevent silent failures, this Python wrapper enforces explicit error handling matching the exact string values from the app's `strings.txt` (Hermes bytecode bundle):
- **Diaper Textures:** `MUCOUS`, `MUSH`, `PEBBLE`, `RUN`, `SOLID`
- **Routines:** `BATH`, `NAILTRIM`, `OUTDOOR`, `PLAY`, `READ`, `TUMMYTIME`, `VITAMIN`

Always check `nara.py`'s internal validation arrays or `strings.txt` when adding new string-based features to avoid UI rendering issues on the mobile side.

## 7. Time Management: Timers vs Durations
The mobile app relies heavily on real-time timers (Start/Stop). However, when interfacing programmatically, you can bypass live timers:
- **Duration fields:** For certain activities like `log_breast_feed`, you can omit an `endDt` and simply pass a duration in milliseconds (e.g., `breastLeftDuration`).
- **Timestamps:** All time fields (`beginDt`, `endDt`, `updateDt`) must be formatted in Unix Epoch **milliseconds** (e.g., `int(time.time() * 1000)`).
- **Sorting (`ord`):** The backend sorts activities using the `ord` property, which is uniquely set to `-beginDt` (negative epoch).

## 8. Reverse Engineering Context
The endpoints and models inside `nara.py` were documented via:
- **HTTP Interception:** Routing the React Native app traffic through proxy interceptors (HTTP Toolkit) to observe the `/instreamz` push and `sync2` pull mechanisms.
- **Hermes Bundle Extraction:** Extracting `.hbc` (Hermes Bytecode) from the APK, converting it into `strings.txt`, and mapping the raw enum strings and API keys.

## Expanding the API

If Nara Baby adds a new activity type or you want to expand the API:
1. Log an activity using the official mobile app.
2. Call `api.get_data()` to fetch the raw JSON payload.
3. Inspect the newly created payload to see the required `type` string and custom fields.
4. Add a new `log_*` wrapper in `nara.py` that accepts pythonic arguments, validates against explicitly known enums, and formats them into the JSON structure expected by Firebase, passing the result to `self.log_activity()`.
