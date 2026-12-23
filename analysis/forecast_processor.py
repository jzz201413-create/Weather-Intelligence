from analysis.weather_condition import describe_code


def get_value(data, key, index):
    values = data.get(key, [])
    if index < len(values):
        return values[index]
    return None


def build_report(location, raw):
    current_data = raw.get("current", {})
    hourly_data = raw.get("hourly", {})
    daily_data = raw.get("daily", {})
    current_time = current_data.get("time", "")
    # Align hourly values with the API current-time field instead of assuming the list starts now.
    times = hourly_data.get("time", [])
    start_index = 0
    if current_time in times:
        start_index = times.index(current_time)
    else:
        for index in range(len(times)):
            if times[index] >= current_time:
                start_index = index
                break
    # Build one stable internal structure so the UI does not depend on raw API field names.
    current = {
        "time": current_time,
        "temperature": current_data.get("temperature_2m"),
        "feels_like": current_data.get("apparent_temperature"),
        "humidity": current_data.get("relative_humidity_2m"),
        "wind_speed": current_data.get("wind_speed_10m"),
        "wind_gusts": current_data.get("wind_gusts_10m"),
        "pressure_msl": current_data.get("pressure_msl", current_data.get("surface_pressure")),
        "precipitation": current_data.get("precipitation"),
        "weather_code": current_data.get("weather_code"),
        "condition": describe_code(current_data.get("weather_code")),
        "rain_probability": get_value(hourly_data, "precipitation_probability", start_index)
    }
    # Keep the current hour and the following hours; older midnight entries are excluded.
    hourly = []
    index = start_index
    end_index = min(start_index + 24, len(times))
    while index < end_index:
        hourly.append({
            "time": times[index],
            "temperature": get_value(hourly_data, "temperature_2m", index),
            "rain_probability": get_value(hourly_data, "precipitation_probability", index),
            "precipitation": get_value(hourly_data, "precipitation", index),
            "wind_speed": get_value(hourly_data, "wind_speed_10m", index),
            "condition": describe_code(get_value(hourly_data, "weather_code", index))
        })
        index += 1
    daily = []
    dates = daily_data.get("time", [])
    index = 0
    while index < len(dates):
        daily.append({
            "date": dates[index],
            "weather_code": get_value(daily_data, "weather_code", index),
            "max": get_value(daily_data, "temperature_2m_max", index),
            "min": get_value(daily_data, "temperature_2m_min", index),
            "rain_probability": get_value(daily_data, "precipitation_probability_max", index),
            "precipitation": get_value(daily_data, "precipitation_sum", index),
            "wind_speed": get_value(daily_data, "wind_speed_10m_max", index),
            "condition": describe_code(get_value(daily_data, "weather_code", index)),
            "sunrise": get_value(daily_data, "sunrise", index),
            "sunset": get_value(daily_data, "sunset", index)
        })
        index += 1
    if current.get("rain_probability") is None and len(hourly) > 0:
        current["rain_probability"] = hourly[0].get("rain_probability")
    if current.get("temperature") is None:
        raise ValueError("天气服务没有返回当前温度数据")
    return {
        "location": location,
        "current": current,
        "hourly": hourly,
        "daily": daily,
        "timezone": raw.get("timezone", location.get("timezone", "")),
        "updated_at": current_time
    }
