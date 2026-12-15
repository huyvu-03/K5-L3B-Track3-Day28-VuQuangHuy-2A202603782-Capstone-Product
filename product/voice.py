"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"\bđê\s+hát\b", re.I)
_TOKEN = re.compile(r"[^\s,.!?]+")


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    latest = -1
    for match in _WRITTEN.finditer(transcript):
        latest = match.start()
        out.update(order_id=f"DH-{match.group(2)}", confidence=0.95, evidence=match.group(), ask_back=False)
    for prefix in _SPOKEN.finditer(transcript):
        if prefix.start() < latest:
            continue
        digits = []
        for token in _TOKEN.finditer(transcript, prefix.end()):
            word = token.group().lower()
            if word in FILLERS:
                continue
            if word not in WORD2DIGIT:
                break
            digits.append(WORD2DIGIT[word])
            if len(digits) == 3:
                evidence = transcript[prefix.start():token.end()]
                out.update(order_id="DH-" + "".join(digits), confidence=0.8,
                           evidence=evidence, ask_back=False)
                break
    return out
