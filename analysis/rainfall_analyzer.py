def analyze_rainfall(probability):
    if probability is None:
        return "暂无数据"
    probability = float(probability)
    if probability >= 80:
        return "极高"
    elif probability >= 60:
        return "高"
    elif probability >= 40:
        return "中等"
    elif probability >= 20:
        return "低"
    return "极低"


def umbrella_advice(probability):
    if probability is None:
        return "降雨数据暂不可用"
    if probability >= 40:
        return "建议携带雨伞"
    return "通常无需携带雨伞"
