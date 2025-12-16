from db_utils import get_connection
import matplotlib.pyplot as plt


def calculate_stats():
    """Pull data from the database and calculate summary statistics."""
    conn = get_connection()
    cur = conn.cursor()

    stats = {}

    # Temperature stats
    cur.execute(
        """
        SELECT AVG(temperature), MIN(temperature), MAX(temperature)
        FROM weather_data;
        """
    )
    avg_temp, min_temp, max_temp = cur.fetchone()
    stats["avg_temp"] = avg_temp
    stats["min_temp"] = min_temp
    stats["max_temp"] = max_temp

    # Average humidity
    cur.execute(
        """
        SELECT AVG(humidity)
        FROM weather_data;
        """
    )
    (avg_humidity,) = cur.fetchone()
    stats["avg_humidity"] = avg_humidity

    # Comfort score: temperature - (humidity / 2)
    cur.execute(
        """
        SELECT AVG(temperature - (humidity / 2.0))
        FROM weather_data;
        """
    )
    (avg_comfort_score,) = cur.fetchone()
    stats["avg_comfort_score"] = avg_comfort_score

    # Average PM2.5 from OpenAQ table
    cur.execute(
        """
        SELECT AVG(pm25)
        FROM openaq_pm25;
        """
    )
    (avg_pm25,) = cur.fetchone()
    stats["avg_pm25"] = avg_pm25

    conn.close()
    return stats


def create_visualizations():
    """Create charts based on the data in the database."""

    # -------- Temperature plot --------
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT time, temperature
        FROM weather_data
        ORDER BY time;
        """
    )
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No weather data available for plotting.")
        return

    times = [r[0] for r in rows]
    temps = [r[1] for r in rows]

    print("Creating temperature plot...")
    plt.figure()
    plt.plot(times, temps)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.title("Hourly Temperature")
    plt.xlabel("Time")
    plt.ylabel("Temperature (°C)")
    plt.show()

    # -------- PM2.5 plot (OpenAQ) --------
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT time, pm25
        FROM openaq_pm25
        ORDER BY time;
        """
    )
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No OpenAQ PM2.5 data available for plotting.")
        return

    aq_times = [r[0] for r in rows]
    pm25_vals = [r[1] for r in rows]

    print("Creating PM2.5 plot...")
    plt.figure()
    plt.plot(aq_times, pm25_vals)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.title("Hourly PM2.5 (OpenAQ)")
    plt.xlabel("Time")
    plt.ylabel("PM2.5 (µg/m³)")
    plt.show()

    # -------- NWS Forecast Temperature Plot --------
    conn = get_connection()
    cur = conn.cursor()

    # Use the most recent forecast run, and JOIN so periods are tied to that forecast
    cur.execute(
        """
        SELECT p.name, p.temperature
        FROM nws_periods p
        JOIN nws_forecasts f
            ON p.forecast_id = f.id
        WHERE f.id = (SELECT MAX(id) FROM nws_forecasts)
        ORDER BY p.start_time;
        """
    )
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No NWS forecast data available for plotting.")
        return

    period_names = [r[0] for r in rows]
    nws_temps = [r[1] for r in rows]

    print("Creating NWS forecast temperature plot...")
    plt.figure(figsize=(12, 5))
    plt.bar(period_names, nws_temps)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.title("NWS Forecast Temperatures")
    plt.xlabel("Forecast Period")
    plt.ylabel("Temperature")
    plt.show()