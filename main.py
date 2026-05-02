"""
main.py — CLI entry-point for the Support Triage Agent.

Usage:
    python main.py input.csv output.csv

Reads support tickets from *input.csv*, runs the full triage pipeline,
and writes results to *output.csv*.  A human-readable reasoning log is
written to *log.txt* alongside the output file.
"""

import csv
import sys
import os
import datetime

from utils import (
    merge_fields,
    normalise,
    safety_check,
    classify_request_type,
    classify_product_area,
    retrieve,
    should_escalate,
    generate_response,
    build_justification,
    compute_confidence,
    infer_domain,
    SAFE_REFUSAL,
)


# ── Column names expected in the input CSV ──────────────────────────────
# The input CSV should have at least "subject" and "issue" columns.
# We also accept "email", "name", "domain", etc. but they are optional.
INPUT_REQUIRED_FIELDS = {"subject", "issue"}

# ── Output schema ───────────────────────────────────────────────────────
OUTPUT_FIELDS = [
    "ticket_id",
    "status",
    "priority",
    "product_area",
    "secondary_area",
    "request_type",
    "confidence",
    "response",
    "justification",
]


def process_ticket(ticket: dict, ticket_id: int) -> dict:
    """
    Run the full triage pipeline on a single ticket.

    Returns a dict matching OUTPUT_FIELDS.
    """
    subject = ticket.get("subject", "")
    issue = ticket.get("issue", "")

    raw_text = merge_fields(subject, issue)
    norm_text = normalise(raw_text)

    log_lines: list[str] = []
    log_lines.append(f"{'='*60}")
    log_lines.append(f"TICKET #{ticket_id}")
    log_lines.append(f"  Subject : {subject}")
    log_lines.append(f"  Issue   : {issue[:120]}{'...' if len(issue) > 120 else ''}")
    log_lines.append(f"  Norm    : {norm_text[:120]}")

    # ── 0. DOMAIN INFERENCE ──────────────────────────────────────────────
    domain = infer_domain(norm_text)
    log_lines.append(f"  Domain  : {domain}")

    # ── 1. SAFETY CHECK ─────────────────────────────────────────────────
    is_safe, safety_reason = safety_check(raw_text)

    if not is_safe:
        log_lines.append(f"  ⚠  SAFETY BLOCK: {safety_reason}")
        confidence = compute_confidence(
            request_type="invalid", status="replied",
            retrieved_docs=[], escalated=False,
            product_area="safety", norm_text=norm_text,
        )
        result = {
            "ticket_id": ticket_id,
            "status": "replied",
            "priority": "",
            "product_area": "safety",
            "secondary_area": "",
            "request_type": "invalid",
            "confidence": confidence,
            "response": SAFE_REFUSAL,
            "justification": build_justification(
                request_type="invalid",
                product_area="safety",
                status="replied",
                safety_reason=safety_reason,
                retrieved_docs=[],
                confidence=confidence,
            ),
        }
        log_lines.append(f"  Result  : {result['status']} / {result['request_type']} (conf={confidence})")
        return result, log_lines

    # ── 2. REQUEST TYPE CLASSIFICATION ───────────────────────────────────
    request_type = classify_request_type(norm_text)
    log_lines.append(f"  ReqType : {request_type}")

    # ── 3. PRODUCT AREA CLASSIFICATION ───────────────────────────────────
    product_area, secondary_area = classify_product_area(norm_text)
    log_lines.append(f"  Area    : {product_area}" + (f" (secondary: {secondary_area})" if secondary_area else ""))

    # ── 4. ESCALATION CHECK ──────────────────────────────────────────────
    escalate, escalation_reason, priority = should_escalate(norm_text)
    log_lines.append(f"  Escalate: {escalate} {f'[{priority}]' if priority else ''} ({escalation_reason})")

    # ── 5. RETRIEVAL ─────────────────────────────────────────────────────
    retrieved_docs = retrieve(raw_text, top_k=3, domain=domain)
    log_lines.append(f"  Retrieved {len(retrieved_docs)} doc(s)")
    for i, doc in enumerate(retrieved_docs):
        log_lines.append(f"    [{i+1}] {doc['domain']}/{doc['section']}")

    # ── 6. DECISION LOGIC ───────────────────────────────────────────────
    if request_type == "invalid":
        status = "replied"
        escalate = False
        escalation_reason = ""
        priority = ""
    elif escalate:
        status = "escalated"
    elif not retrieved_docs:
        status = "escalated"
        escalation_reason = "No relevant documentation found."
        priority = "P2"
    else:
        status = "replied"

    log_lines.append(f"  Status  : {status}")

    # ── 7. CONFIDENCE SCORE ──────────────────────────────────────────────
    confidence = compute_confidence(
        request_type=request_type, status=status,
        retrieved_docs=retrieved_docs, escalated=escalate,
        product_area=product_area, norm_text=norm_text,
    )
    log_lines.append(f"  Confid  : {confidence}")

    # ── 8. RESPONSE GENERATION ──────────────────────────────────────────
    response = generate_response(
        status=status,
        request_type=request_type,
        retrieved_docs=retrieved_docs,
        escalation_reason=escalation_reason,
        original_text=raw_text,
        safety_reason="",
    )

    # ── 9. JUSTIFICATION ────────────────────────────────────────────────
    justification = build_justification(
        request_type=request_type,
        product_area=product_area,
        secondary_area=secondary_area,
        status=status,
        escalation_reason=escalation_reason,
        retrieved_docs=retrieved_docs,
        confidence=confidence,
        priority=priority,
        norm_text=norm_text,
    )

    result = {
        "ticket_id": ticket_id,
        "status": status,
        "priority": priority,
        "product_area": product_area,
        "secondary_area": secondary_area,
        "request_type": request_type,
        "confidence": confidence,
        "response": response,
        "justification": justification,
    }

    log_lines.append(f"  Result  : {result['status']} / {result['request_type']} (conf={confidence})")
    return result, log_lines


def main():
    if len(sys.argv) != 3:
        print("Usage: python main.py <input.csv> <output.csv>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    log_path = os.path.join(os.path.dirname(output_path) or ".", "log.txt")

    if not os.path.isfile(input_path):
        print(f"Error: Input file '{input_path}' not found.")
        sys.exit(1)

    # ── Read input ──────────────────────────────────────────────────────
    with open(input_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        input_headers = set(h.strip().lower() for h in reader.fieldnames or [])

        # Normalise headers
        tickets = []
        for row in reader:
            normalised_row = {k.strip().lower(): v for k, v in row.items()}
            tickets.append(normalised_row)

    # Validate required columns
    missing = INPUT_REQUIRED_FIELDS - input_headers
    if missing:
        print(f"Error: Input CSV missing required columns: {missing}")
        print(f"  Found columns: {input_headers}")
        sys.exit(1)

    print(f"[*] Loaded {len(tickets)} ticket(s) from {input_path}")

    # ── Process ─────────────────────────────────────────────────────────
    results = []
    all_log_lines: list[str] = []
    all_log_lines.append(f"Support Triage Agent — Run Log")
    all_log_lines.append(f"Generated: {datetime.datetime.now().isoformat()}")
    all_log_lines.append(f"Input:  {input_path}")
    all_log_lines.append(f"Output: {output_path}")
    all_log_lines.append("")

    for idx, ticket in enumerate(tickets, start=1):
        result, log_lines = process_ticket(ticket, ticket_id=idx)
        results.append(result)
        all_log_lines.extend(log_lines)
        all_log_lines.append("")

    # ── Summary stats ───────────────────────────────────────────────────
    replied = sum(1 for r in results if r["status"] == "replied")
    escalated = sum(1 for r in results if r["status"] == "escalated")
    types = {}
    for r in results:
        t = r["request_type"]
        types[t] = types.get(t, 0) + 1

    all_log_lines.append("=" * 60)
    all_log_lines.append("SUMMARY")
    all_log_lines.append(f"  Total tickets : {len(results)}")
    all_log_lines.append(f"  Replied       : {replied}")
    all_log_lines.append(f"  Escalated     : {escalated}")
    for t, c in sorted(types.items()):
        all_log_lines.append(f"  {t:20s}: {c}")

    # ── Write output CSV ────────────────────────────────────────────────
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        for result in results:
            writer.writerow(result)

    print(f"[*] Wrote {len(results)} result(s) to {output_path}")

    # ── Write log ───────────────────────────────────────────────────────
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(all_log_lines) + "\n")

    print(f"[*] Reasoning log written to {log_path}")
    print(f"[*] Done. {replied} replied, {escalated} escalated.")


if __name__ == "__main__":
    main()
