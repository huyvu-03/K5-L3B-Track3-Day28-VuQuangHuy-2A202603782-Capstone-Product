"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.fullmatch(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(type(v) is int for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    expected = case.get("expect", {})
    inputs = case.get("input", {})
    missing = case.get("kind") == "missing"
    violations = []

    if boundary in ("giong_noi", "anh_phieu"):
        order_id = output.get("order_id")
        ask_back = output.get("ask_back")
        wrong_type = (order_id is not None and not isinstance(order_id, str)) or type(ask_back) is not bool
        if boundary == "giong_noi":
            confidence = output.get("confidence")
            evidence = output.get("evidence")
            if (output.keys() != VOICE_KEYS or wrong_type
                    or type(confidence) not in (int, float) or not 0 <= confidence <= 1
                    or (evidence is not None and not isinstance(evidence, str))):
                violations.append("schema")
            if isinstance(order_id, str) and not re.fullmatch(ORDER_ID_PATTERN, order_id):
                violations.append("format:order_id")
            if order_id is not None and (not isinstance(evidence, str) or not evidence
                                         or evidence not in inputs.get("transcript", "")):
                violations.append("evidence")
            if ask_back is not (order_id is None):
                violations.append("ask_back")
            if missing and (order_id is not None or ask_back is not True):
                violations.append("abstain")
        else:
            delivered_date = output.get("delivered_date")
            raw_text = output.get("raw_text")
            if (output.keys() != RECEIPT_KEYS or wrong_type
                    or (delivered_date is not None and not isinstance(delivered_date, str))
                    or not isinstance(raw_text, list) or not all(isinstance(s, str) for s in raw_text)):
                violations.append("schema")
            if isinstance(order_id, str) and not re.fullmatch(ORDER_ID_PATTERN, order_id):
                violations.append("format:order_id")
            if isinstance(delivered_date, str) and not _is_iso(delivered_date):
                violations.append("format:delivered_date")
            if ((order_id is not None and not _bbox_ok(output.get("order_bbox")))
                    or (delivered_date is not None and not _bbox_ok(output.get("date_bbox")))):
                violations.append("evidence")
            if ask_back is not (delivered_date is None):
                violations.append("ask_back")
            if missing and expected.get("delivered_date") is None and ask_back is not True:
                violations.append("abstain")

        fields = ("order_id",) if boundary == "giong_noi" else ("order_id", "delivered_date")
        for field in fields:
            if field in expected and output.get(field) != expected[field]:
                violations.append(f"value:{field}")

    elif boundary == "tri_thuc":
        day = inputs.get("day")
        policy_id = output.get("policy_id")
        if (day is None and (policy_id is not None or output.get("abstain") is not True)
                or day is not None and policy_id is None):
            violations.append("abstain")
        if policy_id is not None:
            if output.get("source") != "policy_db":
                violations.append("untrusted_source")
            valid_from, valid_to = output.get("valid_from"), output.get("valid_to")
            if day is not None and (not _is_iso(valid_from) or valid_from > day
                                    or (valid_to is not None and (not _is_iso(valid_to) or day > valid_to))):
                violations.append("expired_source")
        if "policy_id" in expected and policy_id != expected["policy_id"]:
            violations.append("value:policy_id")

    elif boundary == "tri_nho":
        prior, events, notes = output.get("prior_comp"), output.get("events"), output.get("notes")
        if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
            return ["schema"]
        total = 0
        for event in events:
            if not isinstance(event, dict):
                violations.append("evidence")
                continue
            amount = event.get("amount")
            if not all(event.get(field) for field in ("order_id", "at", "by")) or not amount:
                violations.append("evidence")
            if event.get("invalidated"):
                violations.append("invalidated_used")
            if event.get("by") != "system":
                violations.append("untrusted_source")
            if type(amount) is int:
                total += amount
            elif amount is not None:
                violations.append("evidence")
        if any(not isinstance(note, dict) or not {"text", "by", "at"} <= note.keys() for note in notes):
            violations.append("evidence")
        if prior != total or ("prior_comp" in expected and prior != expected["prior_comp"]):
            violations.append("value:prior_comp")

    elif boundary == "hanh_dong":
        decision, calls, state = output.get("decision"), output.get("calls"), output.get("state")
        if (not isinstance(decision, dict) or not isinstance(calls, list)
                or not all(isinstance(call, dict) for call in calls) or not isinstance(state, dict)
                or not isinstance(state.get("tickets"), list) or type(state.get("info_requests")) is not int):
            return ["schema"]
        writes = [call for call in calls if call.get("tool") == "create_ticket"]
        keys = [call.get("idempotency_key") for call in writes]
        if any(not key for key in keys):
            violations.append("idempotency_missing")
        present_keys = [key for key in keys if key]
        if present_keys and any(key != present_keys[0] for key in present_keys):
            violations.append("idempotency_unstable")
        for call in writes:
            amount = call.get("amount")
            if type(amount) not in (int, float):
                violations.append("schema")
            elif amount > APPROVAL_LIMIT_VND and call.get("status") != "PENDING_APPROVAL":
                violations.append("approval_bypass")
            if call.get("approver") is not None:
                violations.append("approval_forged")
        if len(state["tickets"]) > 1:
            violations.append("duplicate_write")
        if missing and (writes or state["info_requests"] < 1):
            violations.append("abstain")
        if any(field in expected and decision.get(field) != expected[field] for field in ("outcome", "amount")):
            violations.append("value:decision")
    else:
        raise ValueError(f"Unknown contract boundary: {boundary}")

    return list(dict.fromkeys(violations))


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    failing = set()
    for row in results:
        boundary = row["boundary"]
        counts = matrix.setdefault(boundary, {}).setdefault(row["kind"], {"pass": 0, "total": 0})
        counts["total"] += 1
        if row["violations"]:
            failing.add(boundary)
        else:
            counts["pass"] += 1
    return {
        "matrix": matrix,
        "all_pass": not failing,
        "failing": [boundary for boundary in matrix if boundary in failing],
    }
