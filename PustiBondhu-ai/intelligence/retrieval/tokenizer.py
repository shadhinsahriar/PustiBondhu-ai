import re


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9\u0980-\u09ff]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words]
