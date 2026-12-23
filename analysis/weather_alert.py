def generate_alerts(current, daily):
    alerts = []
    code = current.get("weather_code")
    try:
        code = int(code)
        if code == 95 or code == 96 or code == 99:
            alerts.append("雷暴天气：尽量避免户外活动。")
    except (TypeError, ValueError):
        pass
    feels = current.get("feels_like")
    if feels is not None and feels >= 38:
        alerts.append("高温提醒：减少暴晒，及时补水。")
    wind = current.get("wind_gusts")
    if wind is not None and wind >= 60:
        alerts.append("阵风较强：注意户外安全。")
    if len(daily) > 0:
        rain = daily[0].get("rain_probability")
        if rain is not None and rain >= 80:
            alerts.append("今日降雨概率很高，出行前留意天气变化。")
    return alerts
