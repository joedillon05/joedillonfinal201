import os
import requests

from config import DEFAULT_LATITUDE, DEFAULT_LONGITUDE
from db_utils import get_connection


def fetch_openaq_pm25(max_items=25, radius_m=25000):
    """Fetch up to max_items PM2.5 measurements from OpenAQ near our coordinates and store them."""
    api_key = os.getenv("OPENAQ_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAQ_API_KEY is not set in your environment.")

    headers = {"X-API-Key": api_key}

    # 1) Find nearby locations that have PM2.5 (parameters_id=2)
    loc_url = "https://api.openaq.org/v3/locations"
    loc_params = {
        # OpenAQ examples show "lat,lon" in the URL; we'll stick to that pattern.
        "coordinates": f"{DEFAULT_LATITUDE},{DEFAULT_LONGITUDE}",
        "radius": radius_m,
        "parameters_id": 2,
        "limit": 5,
    }

    loc_resp = requests.get(loc_url, headers=headers, params=loc_params, timeout=20)
    loc_resp.raise_for_status()
    loc_data = loc_resp.json()
    locations = loc_data.get("results", [])

    if not locations:
        print("No OpenAQ locations found near this point.")
        return

    location_id = locations[0].get("id")
    if location_id is None:
        print("OpenAQ location response missing an id.")
        return

    # 2) Get sensors for that location, pick a PM2.5 sensor (parameter id 2)
    sensors_url = f"https://api.openaq.org/v3/locations/{location_id}/sensors"
    sensors_resp = requests.get(sensors_url, headers=headers, timeout=20)
    sensors_resp.raise_for_status()
    sensors_data = sensors_resp.json()
    sensors = sensors_data.get("results", [])

    pm25_sensor_id = None
    for s in sensors:
        param = s.get("parameter", {})
        if param.get("id") == 2:
            pm25_sensor_id = s.get("id")
            break

    if pm25_sensor_id is None:
        print("Found a location, but no PM2.5 sensor at that location.")
        return

    # 3) Pull measurements for that sensor (limit to max_items)
    meas_url = f"https://api.openaq.org/v3/sensors/{pm25_sensor_id}/measurements"
    meas_params = {"limit": max_items}

    meas_resp = requests.get(meas_url, headers=headers, params=meas_params, timeout=25)
    meas_resp.raise_for_status()
    meas_data = meas_resp.json()
    measurements = meas_data.get("results", [])

    if not measurements:
        print("No OpenAQ measurements returned.")
        return

    conn = get_connection()
    cur = conn.cursor()

    rows_inserted = 0

    for m in measurements:
        period = m.get("period") or {}
        dt_from = period.get("datetimeFrom") or {}
        dt = dt_from.get("utc") or dt_from.get("local")

        value = m.get("value")

        param = m.get("parameter") or {}
        unit = param.get("units")

        # Skip bad rows so we don't crash on float(None)
        if dt is None or value is None:
            continue

        cur.execute(
            """
            INSERT OR IGNORE INTO openaq_pm25 (sensor_id, location_id, time, pm25, unit)
            VALUES (?, ?, ?, ?, ?);
            """,
            (int(pm25_sensor_id), int(location_id), str(dt), float(value), str(unit) if unit else None),
        )

        if cur.rowcount == 1:
            rows_inserted += 1

    conn.commit()
    conn.close()

    print(f"Saved {rows_inserted} NEW OpenAQ PM2.5 rows (max {max_items}).")