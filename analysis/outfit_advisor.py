def generate_advice(current, rainfall_level):
    temp = current.get("feels_like")
    if temp is None:
        temp = current.get("temperature")
    if temp is None:
        clothing = "温度数据不足，请根据实际体感着装"
    elif temp >= 33:
        clothing = "轻薄、透气、吸汗的衣物"
    elif temp >= 27:
        clothing = "短袖或轻薄上衣"
    elif temp >= 20:
        clothing = "短袖，可准备薄外套"
    elif temp >= 15:
        clothing = "长袖及薄外套"
    else:
        clothing = "保暖外套及长裤"
    rain = current.get("rain_probability")
    umbrella = False
    if rain is not None and rain >= 40:
        umbrella = True
    wind = current.get("wind_speed")
    notes = []
    if umbrella:
        notes.append("降雨概率较高，建议携带雨伞。")
    if wind is not None and wind >= 35:
        notes.append("风速较高，户外活动注意防风。")
    if temp is not None and temp >= 33:
        notes.append("体感炎热，注意补水并避免暴晒。")
    if len(notes) == 0:
        notes.append("天气条件暂无明显风险，按舒适度选择衣物。")
    return {"clothing": clothing, "umbrella": umbrella, "notes": notes}
