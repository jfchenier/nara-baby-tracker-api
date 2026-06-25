# Nara Baby API (Unofficial)

A reverse-engineered, unofficial Python API wrapper for the Nara Baby mobile app. This repository allows you to programmatically read, stream, and log activities (like feeds, sleep, and diaper changes) directly to the Nara Baby Firebase backend. It is perfect for automating tracking or integrating your baby's data into smart home dashboards like **Home Assistant**.

## Features
- **Full Tracking Support**: Log sleep, feeds (breast/bottle/solids), diaper changes, pumping sessions, measurements, and milestones.
- **Real-Time Streaming**: Includes Server-Sent Events (SSE) support to instantly push new events to your scripts without historical bloat.
- **Advanced Trends**: Comes with a standalone `trends.py` script that calculates exact 1, 7, and 14-day trends matching the mobile app's statistics (including daytime vs nighttime breakdowns).
- **Stateless & Synchronous**: Built on standard Python `requests` for maximum compatibility and ease of use.

## Setup & Authentication

Authentication relies on your official Nara Baby email and password. For security, do not hardcode these values. Instead, expose them as environment variables:

```bash
export NARA_EMAIL="your_nara_email@domain.com"
export NARA_PASSWORD="your_nara_password"
```

## Quick Start

```python
from nara import NaraAPI
import os

api = NaraAPI(email=os.environ.get("NARA_EMAIL"), password=os.environ.get("NARA_PASSWORD"))

# Log a diaper change
api.log_diaper(pee=True, poop=False, note="Morning diaper")

# Fetch all historical tracks
tracks = api.get_data()
print(f"Total tracked events: {len(tracks)}")
```

## Documentation

For comprehensive details on all available methods, parameters, and features, refer to the documentation in the `/docs` folder:

- 📖 **[API Reference](docs/API_REFERENCE.md)**: Detailed breakdown of the `NaraAPI` methods, parameters, SSE Streaming, and the `TrendsHelper`.
- 🛠️ **[Developer Guide](docs/DEVELOPER_GUIDE.md)**: Details on how the Nara Baby Firebase architecture was reverse-engineered, including enum mappings and validation rules.

## Using the Trends Helper

The included `trends.py` script is a powerful utility for analyzing your data. It calculates precise rolling averages for your dashboard.

```bash
python3 trends.py
```

## Disclaimer
This project is an unofficial open-source wrapper. It is not affiliated with, endorsed by, or associated with Nara Baby. Use at your own risk.
