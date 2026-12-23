import requests
from config.settings import REQUEST_TIMEOUT


class LocationError(Exception):
    pass


def geocode_city(city):
    city = city.strip()
    if city == "":
        raise LocationError("请输入城市名称。")
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 10, "language": "zh", "format": "json"}
    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise LocationError("城市查询服务返回的数据格式无效。")
        results = data.get("results", [])
        if not isinstance(results, list):
            raise LocationError("城市查询服务返回的数据格式无效。")
    except requests.Timeout:
        raise LocationError("城市查询超时，请稍后重试。")
    except requests.ConnectionError:
        raise LocationError("无法连接城市查询服务，请检查网络。")
    except requests.RequestException:
        raise LocationError("城市查询服务暂时不可用。")
    except ValueError:
        raise LocationError("城市查询服务返回的数据无法读取。")
    results = [item for item in results if isinstance(item, dict)]
    if not results:
        raise LocationError("没有找到该城市，请尝试英文名称。")
    # Geocoding can return unrelated places for short numeric queries. Prefer
    # exact name matches and otherwise rank meaningful city results first.
    normalized = " ".join(city.casefold().split())
    exact = [item for item in results if " ".join(str(item.get("name", "")).casefold().split()) == normalized]
    candidates = exact or results
    item = max(candidates, key=lambda result: (bool(result.get("admin1")), bool(result.get("country")), -len(str(result.get("name", "")))))
    latitude = item.get("latitude")
    longitude = item.get("longitude")
    if latitude is None or longitude is None:
        raise LocationError("城市定位结果缺少经纬度。")
    return {
        "name": item.get("name", city),
        "country": item.get("country", ""),
        "admin1": item.get("admin1", ""),
        "latitude": latitude,
        "longitude": longitude,
        "timezone": item.get("timezone", "auto")
    }


def locate_current_device():
    """Estimate the computer's location from its public IP address."""
    try:
        response = requests.get("https://ipwho.is/", timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
    except requests.Timeout:
        raise LocationError("定位服务响应超时，请稍后重试。")
    except requests.ConnectionError:
        raise LocationError("无法连接定位服务，请检查网络。")
    except requests.RequestException:
        raise LocationError("定位服务暂时不可用。")
    except ValueError:
        raise LocationError("定位服务返回的数据无法读取。")
    if not isinstance(data, dict) or not data.get("success"):
        raise LocationError("暂时无法识别当前网络位置。")
    latitude, longitude = data.get("latitude"), data.get("longitude")
    if latitude is None or longitude is None:
        raise LocationError("定位服务没有返回有效坐标。")
    timezone = data.get("timezone")
    if isinstance(timezone, dict):
        timezone = timezone.get("id")
    return {
        "name": data.get("city") or data.get("region") or data.get("country") or "当前位置",
        "country": data.get("country", ""),
        "admin1": data.get("region", ""),
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone or "auto",
        "location_source": "ip"
    }
