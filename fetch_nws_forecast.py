import requests
from db_utils import get_connection


def fetch_nws_forecast():
    """Fetch forecast data from the National Weather Service and store it in the database."""
    # Forecast grid for the Ann Arbor area
    office = "DTX"
    grid_x = 65
    grid_y = 33

    url = f"https://api.weather.gov/gridpoints/{office}/{grid_x},{grid_y}/forecast"

    headers = {
        "User-Agent": "si201_final_project (your_email@umich.edu)"
    }

    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()
    data = response.json()

    properties = data.get("properties", {})
    updated = properties.get("updated")
    periods = properties.get("periods", [])

    if not periods:
        print("No NWS forecast periods returned.")
        return

    conn = get_connection()
    cur = conn.cursor()

    grid_id = f"{office}-{grid_x},{grid_y}"

    # Insert main forecast record
    cur.execute(
        """
        INSERT INTO nws_forecasts (grid_id, updated)
        VALUES (?, ?);
        """,
        (grid_id, updated),
    )

    forecast_id = cur.lastrowid

    rows_inserted = 0

    # Insert each period linked to forecast_id
    for p in periods:
        name = p.get("name")
        start_time = p.get("startTime")
        end_time = p.get("endTime")
        temperature = p.get("temperature")
        temperature_unit = p.get("temperatureUnit")
        wind_speed = p.get("windSpeed")
        wind_direction = p.get("windDirection")
        short_forecast = p.get("shortForecast")
        detailed_forecast = p.get("detailedForecast")

        cur.execute(
            """
            INSERT INTO nws_periods (
                forecast_id,
                name,
                start_time,
                end_time,
                temperature,
                temperature_unit,
                wind_speed,
                wind_direction,
                short_forecast,
                detailed_forecast
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                forecast_id,
                name,
                start_time,
                end_time,
                temperature,
                temperature_unit,
                wind_speed,
                wind_direction,
                short_forecast,
                detailed_forecast,
            ),
        )
        rows_inserted += 1

    conn.commit()
    conn.close()

    print(f"Saved {rows_inserted} NWS forecast periods.")