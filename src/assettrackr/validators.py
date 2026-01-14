SERIAL_REQUIRED_CATEGORIES = {
    "mobile phone",
    "laptop",
    "desktop",
    "server",
    "tablet",
}

CATEGORY_ALIASES = {
    "phone" : "mobile phone",
    "cell phone" : "mobile phone",
    "iphone" : "mobile phone",
    "android" : "mobile phone",
    "galaxy" : "mobile phone",
    "ipad" : "tablet",
}

def normalize_category(category: str | None) -> str:
    cat = (category or "").strip().lower()
    return CATEGORY_ALIASES.get(cat, cat)

def validate_serial_number(category: str | None, serial_number: str | None) -> None:
    cat = normalize_category(category)
    sn = (serial_number or "").strip().upper()

    if cat in SERIAL_REQUIRED_CATEGORIES and not sn:
        raise ValueError(
            f"Serial number is required for category '{category}'. "
            "Required categories: mobile phone, laptop, desktop, server, and tablet."
        )