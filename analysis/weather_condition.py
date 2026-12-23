from config.constants import WEATHER_CODES


def describe_code(code):
    try:
        number = int(code)
        return WEATHER_CODES.get(number, "未知天气")
    except (TypeError, ValueError):
        return "未知天气"
