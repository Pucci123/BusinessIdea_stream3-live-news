from urllib.parse import quote_plus

def to_query_param(q: str) -> str:
    q = (q or "").strip()
    if not q:
        return ""
    return quote_plus(q)
