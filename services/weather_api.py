import requests
from config.settings import REQUEST_TIMEOUT


class WeatherAPIError(Exception):
    pass


def fetch_weather(location):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_gusts_10m,pressure_msl,surface_pressure",
        "hourly": "temperature_2m,precipitation_probability,precipitation,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,precipitation_probability_max,precipitation_sum,wind_speed_10m_max",
        "forecast_days": 7,
        "timezone": location.get("timezone", "auto"),
        "wind_speed_unit": "kmh"
    }
    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
    except requests.Timeout:
        raise WeatherAPIError("天气服务响应超时，请稍后重试。")
    except requests.ConnectionError:
        raise WeatherAPIError("无法连接天气服务，请检查网络连接。")
    except requests.HTTPError:
        raise WeatherAPIError("天气服务暂时不可用，服务器返回错误。")
    except requests.RequestException:
        raise WeatherAPIError("天气请求失败，请稍后重试。")
    except ValueError:
        raise WeatherAPIError("天气服务返回的数据不是有效 JSON。")
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("current"), dict)
        or not isinstance(data.get("hourly"), dict)
        or not isinstance(data.get("daily"), dict)
        or not isinstance(data["hourly"].get("time"), list)
        or not isinstance(data["daily"].get("time"), list)
    ):
        raise WeatherAPIError("天气服务返回的数据不完整。")
    return data
