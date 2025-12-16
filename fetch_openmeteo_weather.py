import requests

from config import DEFAULT_LATITUDE, DEFAULT_LONGITUDE
from db_utils import get_connection


def fetch_openmeteo_weather(limit=25):
    """Fetch hourly weather data from Open-Meteo and store up to 25 NEW rows each run."""
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": DEFAULT_LATITUDE,
        "longitude": DEFAULT_LONGITUDE,
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "forecast_days": 16,
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    temps = hourly.get("temperature_2m", [])
    hums = hourly.get("relative_humidity_2m", [])
    winds = hourly.get("wind_speed_10m", [])

    if not times:
        print("No hourly weather data returned from Open-Meteo.")
        return

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT MAX(time) FROM weather_data;")
    (last_time,) = cur.fetchone()

    rows_inserted = 0

    for t, temp, hum, wind in zip(times, temps, hums, winds):
        if last_time is not None and t <= last_time:
            continue

        cur.execute(
            """
            INSERT OR IGNORE INTO weather_data (time, temperature, humidity, wind_speed)
            VALUES (?, ?, ?, ?);
            """,
            (t, float(temp), float(hum), float(wind)),
        )

        if cur.rowcount == 1:
            rows_inserted += 1

        if rows_inserted >= limit:
            break

    conn.commit()
    conn.close()

    print(f"Saved {rows_inserted} NEW weather rows from Open-Meteo (max {limit}).")