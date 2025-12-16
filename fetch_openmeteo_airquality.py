import requests

from config import DEFAULT_LATITUDE, DEFAULT_LONGITUDE
from db_utils import get_connection


def fetch_openmeteo_airquality(limit=25):
    """Fetch hourly air quality data and store up to 25 NEW rows each run."""
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": DEFAULT_LATITUDE,
        "longitude": DEFAULT_LONGITUDE,
        "hourly": "pm2_5,pm10,ozone",
        "forecast_days": 7,
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    pm25_vals = hourly.get("pm2_5", [])
    pm10_vals = hourly.get("pm10", [])
    ozone_vals = hourly.get("ozone", [])

    if not times:
        print("No hourly air quality data returned from Open-Meteo.")
        return

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT MAX(time) FROM air_quality_data;")
    (last_time,) = cur.fetchone()

    rows_inserted = 0
    rows_skipped = 0

    for t, pm25, pm10, ozone in zip(times, pm25_vals, pm10_vals, ozone_vals):
        if last_time is not None and t <= last_time:
            continue

        # Some hours come back as None. Skip those.
        if pm25 is None or pm10 is None or ozone is None:
            rows_skipped += 1
            continue

        cur.execute(
            """
            INSERT OR IGNORE INTO air_quality_data (time, pm25, pm10, ozone)
            VALUES (?, ?, ?, ?);
            """,
            (t, float(pm25), float(pm10), float(ozone)),
        )

        if cur.rowcount == 1:
            rows_inserted += 1

        if rows_inserted >= limit:
            break

    conn.commit()
    conn.close()

    print(
        f"Saved {rows_inserted} NEW air quality rows from Open-Meteo (max {limit}). "
        f"Skipped {rows_skipped} rows with missing values."
    )