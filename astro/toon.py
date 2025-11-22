# ---------------------------------------------------------
# TOON: Token Optimized Object Notation Encoder
# ---------------------------------------------------------

def to_toon(data, depth=0):
    """
    Convert JSON-like dict/list into compact TOON format.
    Example:
    {"sun":{"sign":"Leo","deg":12}} ->
    (sun:(sign:"Leo";deg:12))
    """

    indent = ""  # No indentation for token efficiency

    # ---- handle None ----
    if data is None:
        return "null"

    # ---- handle primitives ----
    if isinstance(data, (int, float)):
        return str(data)

    if isinstance(data, str):
        # escape quotes
        return f"\"{data}\""

    # ---- handle lists ----
    if isinstance(data, list):
        inner = ";".join([to_toon(x) for x in data])
        return f"[{inner}]"

    # ---- handle dicts ----
    if isinstance(data, dict):
        parts = []
        for key, val in data.items():
            parts.append(f"{key}:{to_toon(val)}")
        inner = ";".join(parts)
        return f"({inner})"

    # fallback
    return f"\"{str(data)}\""
