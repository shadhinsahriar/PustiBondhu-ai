import re

LINE = re.compile(r"^\s*(?P<name>[A-Za-z][A-Za-z0-9 ()/-]*?)\s*[:=]\s*(?P<value>\d+(?:\.\d+)?)"
                  r"\s*(?P<unit>[^\s(]*)\s*\(\s*(?P<low>\d+(?:\.\d+)?)\s*-\s*(?P<high>\d+(?:\.\d+)?)\s*\)")


def parse_report(text: str) -> list[dict]:
    results = []
    for line in text.splitlines():
        match = LINE.match(line)
        if not match:
            continue
        value, low, high = (float(match[key]) for key in ("value", "low", "high"))
        status = "Low" if value < low else "High" if value > high else "Normal"
        results.append({"name": match["name"], "value": value, "unit": match["unit"], "status": status})
    return results
