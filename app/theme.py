"""Shared colours and formatting for the dashboard."""
PRIMARY = "#E50914"
ACCENT = "#F5C518"
BACKGROUND = "#0E1117"
PALETTE = ["#E50914", "#F5C518", "#2E86AB", "#7FB069", "#9B5DE5",
           "#F15BB5", "#00BBF9", "#FEE440", "#8AC926", "#FF7B00"]

def usd(value):
    """Format a USD amount compactly, e.g. USD 1.24B / USD 237.0M."""
    if value is None or value != value:  # None or NaN
        return "—"
    sign = "-" if value < 0 else ""
    v = abs(float(value))
    if v >= 1e9:
        return f"{sign}USD {v/1e9:,.2f}B"
    if v >= 1e6:
        return f"{sign}USD {v/1e6:,.1f}M"
    return f"{sign}USD {v:,.0f}"
