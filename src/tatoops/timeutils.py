from __future__ import annotations

def hhmm_to_min(hhmm: str) -> int:
    hh, mm = hhmm.split(":")
    return int(hh) * 60 + int(mm)

def min_to_hhmm(m: int) -> str:
    m = int(m)
    hh = (m // 60) % 24
    mm = m % 60
    return f"{hh:02d}:{mm:02d}"
