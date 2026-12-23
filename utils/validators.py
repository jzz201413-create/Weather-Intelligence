def validate_city(value):
    """Validate the city text before sending it to the geocoding service."""
    if not isinstance(value, str):
        return False, "城市名称格式无效。"
    value = value.strip()
    if value == "":
        return False, "请输入城市名称。"
    if len(value) > 80:
        return False, "城市名称不能超过80个字符。"
    # Open-Meteo may interpret numeric input as a place code and return an
    # unrelated result. A city query must contain at least one letter.
    if not any(character.isalpha() for character in value):
        return False, "请输入城市名称，不能只输入数字。"
    return True, value
