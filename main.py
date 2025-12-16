from db_utils import create_tables
from fetch_openmeteo_weather import fetch_openmeteo_weather
from fetch_nws_forecast import fetch_nws_forecast
from analyze_and_visualize import calculate_stats, create_visualizations
from fetch_openaq_pm25 import fetch_openaq_pm25



def main():
    print("Weather project starting up...")
    create_tables()
    fetch_openmeteo_weather()
    fetch_openaq_pm25()
    fetch_nws_forecast()

    stats = calculate_stats()
    print("Summary stats:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    create_visualizations()
    print("Done.")


if __name__ == "__main__":
    main()