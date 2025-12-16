import sqlite3
from config import DB_NAME


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS weather_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time TEXT UNIQUE,
            temperature REAL,
            humidity REAL,
            wind_speed REAL
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS air_quality_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time TEXT UNIQUE,
            pm25 REAL,
            pm10 REAL,
            ozone REAL
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS nws_forecasts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grid_id TEXT,
            updated TEXT
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS nws_periods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            forecast_id INTEGER,
            name TEXT,
            start_time TEXT,
            end_time TEXT,
            temperature REAL,
            temperature_unit TEXT,
            wind_speed TEXT,
            wind_direction TEXT,
            short_forecast TEXT,
            detailed_forecast TEXT,
            FOREIGN KEY (forecast_id) REFERENCES nws_forecasts(id)
        );
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS openaq_pm25 (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_id INTEGER,
            location_id INTEGER,
            time TEXT UNIQUE,
            pm25 REAL,
            unit TEXT
        );
        """
    )
    conn.commit()
    conn.close()