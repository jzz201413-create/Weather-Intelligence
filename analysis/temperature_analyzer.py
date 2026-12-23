def analyze_temperature(temp, feels_like):
    value = feels_like
    if value is None:
        value = temp
    if value is None:
        return "暂无温度数据"
    if value >= 38:
        return "极热：减少长时间户外活动"
    elif value >= 33:
        return "炎热：注意补水，选择透气衣物"
    elif value >= 28:
        return "偏热：建议轻薄透气衣物"
    elif value >= 22:
        return "舒适偏暖：短袖或薄长袖"
    elif value >= 15:
        return "偏凉：建议准备薄外套"
    return "寒冷：建议穿着保暖外套"
