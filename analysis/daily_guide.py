def _number(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def build_daily_guide(report):
    """Turn today's forecast into practical, readable outing suggestions."""
    current = report.get("current", {})
    daily = report.get("daily", [])
    today = daily[0] if daily else {}
    high = _number(today.get("max"))
    low = _number(today.get("min"))
    feels = _number(current.get("feels_like"))
    temperature = feels if feels is not None else _number(current.get("temperature"))
    high = high if high is not None else temperature
    low = low if low is not None else temperature
    rain = _number(today.get("rain_probability"))
    if rain is None:
        rain = _number(current.get("rain_probability"))
    wind = max(filter(None, (_number(current.get("wind_speed")), _number(current.get("wind_gusts")), _number(today.get("wind_speed")))), default=0)
    pressure = _number(current.get("pressure_msl"))
    codes = []
    for value in (current.get("weather_code"), report.get("daily", [{}])[0].get("weather_code") if report.get("daily") else None):
        code = _number(value)
        if code is not None:
            codes.append(int(code))
    condition = str(today.get("condition", ""))
    snow = any(code in (71, 73, 75, 77, 85, 86) for code in codes) or "雪" in condition
    storm = any(code in (95, 96, 99) for code in codes) or "雷暴" in condition
    fog = any(code in (45, 48) for code in codes) or "雾" in condition
    frozen_rain = any(code in (56, 57, 66, 67) for code in codes) or "冻雨" in condition or "冻毛毛雨" in condition
    temperature_range = "温度区间暂缺"
    if high is not None and low is not None:
        temperature_range = f"最高 {high:.0f}°  ·  最低 {low:.0f}°"

    if snow or frozen_rain or (low is not None and low <= 2):
        clothing = "保暖分层穿搭：贴身保暖层、厚外套与长裤。"
    elif high is not None and high >= 32:
        clothing = "轻薄速干上衣与透气下装；准备遮阳帽，户外多补水。"
    elif high is not None and high >= 26:
        clothing = "短袖或轻薄上衣；空调环境可带一件薄外套。"
    elif high is not None and high >= 19:
        clothing = "长袖或薄针织；早晚温差明显时加一层外套。"
    elif high is not None and high >= 12:
        clothing = "长袖打底加轻外套，早晚再添一层。"
    else:
        clothing = "保暖内层、厚外套和长裤，优先照顾手脚保暖。"

    gear = []
    if storm:
        gear.append("雷暴时优先找室内避雨处，避免在户外撑伞或停留在高处。")
    elif snow or frozen_rain:
        gear.extend(("防水防滑鞋底", "保暖手套与帽子", "雪地活动可加护目镜"))
    elif rain is not None and rain >= 70:
        gear.extend(("折叠伞或轻便雨衣", "防水鞋；长时间户外可带替换袜子"))
    elif rain is not None and rain >= 35:
        gear.append("带一把轻便折叠伞，以备短时阵雨。")
    else:
        gear.append("通常不需要雨具。")
    if wind >= 30:
        gear.append("风较大，带防风外层；阵风强时别用大伞。")

    precautions = []
    if high is not None and high >= 32:
        precautions.append("午后减少暴晒，补水并安排遮阴或室内休息。")
    if low is not None and low <= 5:
        precautions.append("清晨和夜间偏冷，出门前加衣并留意路面结冰。")
    if rain is not None and rain >= 60:
        precautions.append("降雨概率较高，预留通勤时间，出发前再看一眼雷达或预报。")
    if wind >= 35:
        precautions.append("注意阵风和高处、树下环境，骑行时降低速度。")
    if fog:
        precautions.append("能见度可能偏低，过街与驾车时放慢速度。")
    if storm:
        precautions.append("雷暴期间暂停户外运动，远离空旷地和孤立树木。")
    if not precautions:
        precautions.append("天气没有明显出行限制，按体感安排节奏即可。")

    if storm or (wind >= 45 and rain is not None and rain >= 60):
        activities = ["美术馆或展览", "书店与咖啡馆", "室内运动空间"]
    elif snow:
        activities = ["正规雪场或雪地公园", "室内展馆", "有防滑步道的观景点"]
    elif rain is not None and rain >= 60:
        activities = ["博物馆或水族馆", "室内市集", "书店与咖啡馆"]
    elif high is not None and high >= 32:
        activities = ["空调展馆", "傍晚的林荫公园", "临水步道的短程散步"]
    elif not fog and wind < 30 and (rain is None or rain < 35):
        activities = ["植物园或城市公园", "临水步道", "轻松骑行或露天咖啡"]
    else:
        activities = ["城市公园短程散步", "书店与咖啡馆", "室内展览"]

    if pressure is None:
        mood = "今天的心情不用天气来打分。给自己留一点余地，先做一件让你舒服的小事。"
        mood_tag = "气压数据暂缺"
    elif pressure <= 1005:
        mood = "低气压日，别要求自己把所有事一次做完。把任务拆小，完成一件就值得肯定；也可以找个人聊聊，慢慢来。"
        mood_tag = "低气压 · 给自己一点空间"
    elif pressure >= 1018:
        mood = "气压偏高，借着天气给今天添一点轻快：出去走走、听喜欢的歌，或约个人喝杯咖啡。"
        mood_tag = "高气压 · 给好心情加点分"
    else:
        mood = "气压平稳，按自己的节奏来。一段短散步或一顿喜欢的午餐，也足够让今天松一口气。"
        mood_tag = "气压平稳 · 按自己的节奏"

    return {
        "temperature_range": temperature_range,
        "clothing": clothing,
        "gear": gear,
        "precautions": precautions,
        "activities": activities,
        "pressure": pressure,
        "mood_tag": mood_tag,
        "mood": mood,
    }
