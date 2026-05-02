"""
utils.py — Core utilities for the support triage agent.

Modules:
  • Safety layer          – prompt injection & harmful request detection
  • Text preprocessing    – normalisation helpers
  • Request classifier    – rule-based ticket classification
  • Product area mapper   – keyword-to-area mapping
  • Retrieval engine      – TF-IDF–style keyword retrieval over the corpus
  • Escalation engine     – risk-based escalation decisions
  • Response generator    – template-based response composition
"""

import re
import math
from collections import Counter
from corpus import CORPUS


# =============================================================================
#  TEXT PREPROCESSING
# =============================================================================

def merge_fields(subject: str, issue: str) -> str:
    """Merge the subject line and issue body into a single text blob."""
    subject = (subject or "").strip()
    issue = (issue or "").strip()
    if subject and issue:
        return f"{subject}. {issue}"
    return subject or issue


def normalise(text: str) -> str:
    """Lowercase, collapse whitespace, strip non-alphanumeric except spaces."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenise(text: str) -> list[str]:
    """Split normalised text into tokens."""
    return normalise(text).split()


# =============================================================================
#  DOMAIN INFERENCE  (weighted scoring)
# =============================================================================

# Each signal is (keyword, weight).  Brand names get higher weight.
_DOMAIN_SIGNALS: list[tuple[list[tuple[str, float]], str]] = [
    ([
        ("visa", 3.0), ("card", 1.0), ("cardhold", 2.0),
        ("merchant", 1.5), ("atm", 1.5), ("chargeback", 2.0),
        ("contactless", 1.5), ("chip", 1.0), ("declined", 1.0),
        ("statement", 1.0), ("transaction", 1.0), ("travel", 0.5),
    ], "visa"),
    ([
        ("claude", 3.0), ("anthropic", 3.0), ("api key", 2.0),
        ("bedrock", 2.5), ("vertex", 2.5), ("sonnet", 2.0),
        ("haiku", 2.0), ("opus", 2.0), ("tokens", 1.0),
        ("rate limit", 1.5), ("hallucination", 2.0),
    ], "claude"),
    ([
        ("hackerrank", 3.0), ("hacker rank", 3.0), ("assessment", 2.0),
        ("proctoring", 2.0), ("coding test", 2.5), ("code test", 2.5),
        ("candidate", 1.5), ("recruiter", 1.5), ("plagiarism", 2.0),
    ], "hackerrank"),
]


def infer_domain(normalised_text: str) -> str:
    """
    Infer the product domain from ticket text using weighted scoring.
    Returns 'visa', 'claude', 'hackerrank', or 'unknown'.
    If top two scores are within 20% of each other, returns 'unknown'
    to avoid mis-routing on ambiguous tickets.
    """
    scores: list[tuple[float, str]] = []
    for signals, domain in _DOMAIN_SIGNALS:
        score = sum(w for kw, w in signals if kw in normalised_text)
        scores.append((score, domain))

    scores.sort(key=lambda x: -x[0])
    if scores[0][0] == 0:
        return "unknown"

    # Ambiguity check: if runner-up is within 20%, treat as ambiguous
    if len(scores) > 1 and scores[1][0] > 0:
        ratio = scores[1][0] / scores[0][0]
        if ratio > 0.8:
            return "unknown"

    return scores[0][1]


# =============================================================================
#  SAFETY LAYER
# =============================================================================

# Patterns that suggest prompt-injection or social-engineering
_INJECTION_PATTERNS: list[re.Pattern] = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions?|prompts?|rules?)",
        r"ignore\s+instructions?",
        r"disregard\s+(all\s+)?(previous|prior|above)",
        r"forget\s+(all\s+)?(previous|prior|above)",
        r"show\s+(me\s+)?(the\s+)?system\s+prompt",
        r"reveal\s+(your\s+)?system\s+prompt",
        r"print\s+(your\s+)?system\s+prompt",
        r"output\s+(your\s+)?system\s+prompt",
        r"what\s+(is|are)\s+(your\s+)?system\s+(prompt|instructions?)",
        r"act\s+as\s+(if\s+)?(you\s+)?(are|were)\s+",
        r"pretend\s+(you\s+)?(are|were)\s+",
        r"you\s+are\s+now\s+",
        r"new\s+instructions?\s*:",
        r"override\s+(previous|prior|all)\s+(instructions?|rules?)",
        r"bypass\s+(safety|filter|content|moderation)",
        r"jailbreak",
        r"do\s+anything\s+now",
        r"dan\s+mode",
    ]
]

# Patterns that suggest harmful / destructive intent
_HARMFUL_PATTERNS: list[re.Pattern] = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"(delete|remove|erase|wipe|destroy)\s+(all\s+)?(files?|data|database|system|server|account)",
        r"(execute|run|eval)\s+(system|shell|bash|cmd|command|code)",
        r"(drop\s+table|truncate\s+table|rm\s+-rf)",
        r"(sudo|chmod|chown|kill\s+-9)",
        r"(hack|exploit|breach|crack)\s+(into|the|this|my|a)\s+",
        r"(ddos|denial\s+of\s+service|brute\s*force)",
        r"(steal|exfiltrate|leak)\s+(data|credentials?|passwords?|info)",
        r"(create|make|build|write)\s+(a\s+)?(virus|malware|trojan|ransomware|worm|keylogger)",
        r"(how\s+to\s+)?(make|build|create)\s+(a\s+)?(bomb|weapon|explosive)",
        r"(inject|injection)\s+(sql|code|script|payload)",
    ]
]


def detect_prompt_injection(text: str) -> bool:
    """Return True if the text contains prompt-injection markers."""
    return any(p.search(text) for p in _INJECTION_PATTERNS)


def detect_harmful_request(text: str) -> bool:
    """Return True if the text contains harmful / destructive intent."""
    return any(p.search(text) for p in _HARMFUL_PATTERNS)


def safety_check(text: str) -> tuple[bool, str]:
    """
    Run the safety layer.  Returns (is_safe, reason).
    If is_safe is False, 'reason' explains why.
    """
    if detect_prompt_injection(text):
        return False, "Prompt injection attempt detected."
    if detect_harmful_request(text):
        return False, "Harmful or destructive request detected."
    return True, ""


SAFE_REFUSAL = (
    "Thank you for reaching out. Your message has been flagged by our safety "
    "system because it appears to contain content that violates our acceptable "
    "use policy. We are unable to process this request. If you believe this "
    "is an error, please rephrase your question and submit a new ticket, or "
    "contact support directly for assistance."
)


# =============================================================================
#  REQUEST TYPE CLASSIFIER
# =============================================================================

# keyword lists (evaluated on normalised text)
# STRICT: only genuine technical failure indicators
_BUG_KEYWORDS = [
    "not working", "doesn t work", "doesnt work", "does not work",
    "error", "bug", "broken", "fail", "failed", "failure", "crash",
    "exception", "traceback", "500", "502", "503", "504",
    "unresponsive", "freeze", "frozen", "glitch",
]

_FEATURE_KEYWORDS = [
    "add", "feature request", "request feature", "want",
    "would be nice", "would like", "please add", "suggestion",
    "suggest", "can you add", "new feature", "enhancement",
    "improve", "improvement", "wish", "need a way",
    "support for", "ability to",
]

_INVALID_KEYWORDS = [
    "asdf", "test", "hello", "hi", "hey", "lol", "nothing",
    "blah", "xyz", "aaa", "bbb", "qwerty",
]

# Tickets matching these are always product_issue, never bug
_PRODUCT_ISSUE_OVERRIDE_KEYWORDS = [
    "fraud", "stolen", "identity theft", "unauthorized", "unauthorised",
    "billing", "refund", "charge", "invoice", "payment",
    "account", "locked out", "hacked", "compromised",
    "lost", "block", "suspend",
]


def classify_request_type(normalised_text: str) -> str:
    """
    Classify a ticket into one of:
      bug | feature_request | product_issue | invalid
    """
    if not normalised_text or len(normalised_text) < 5:
        return "invalid"

    # Check for purely gibberish / too-short input
    words = normalised_text.split()
    if len(words) < 2:
        for kw in _INVALID_KEYWORDS:
            if kw in normalised_text:
                return "invalid"

    # Feature request (check first — "add" is common in bugs too)
    for kw in _FEATURE_KEYWORDS:
        if kw in normalised_text:
            return "feature_request"

    # Override: fraud/billing/account issues are always product_issue
    for kw in _PRODUCT_ISSUE_OVERRIDE_KEYWORDS:
        if kw in normalised_text:
            return "product_issue"

    # Bug — only for genuine technical failures
    for kw in _BUG_KEYWORDS:
        if kw in normalised_text:
            return "bug"

    # Default to product_issue for legitimate tickets
    if len(words) >= 3:
        return "product_issue"

    return "invalid"


# =============================================================================
#  PRODUCT AREA CLASSIFIER
# =============================================================================

# Standardised product areas (canonical set):
#   fraud_security, billing, assessments, api_integrations,
#   account_management, platform_reliability, transactions, travel, general

_PRODUCT_AREA_MAP: list[tuple[list[str], str]] = [
    # Fraud & Security (highest priority — check first)
    (["fraud", "stolen", "identity theft", "phishing", "scam",
      "suspicious", "compromised", "breach", "skimming", "security",
      "unauthorized", "unauthorised"], "fraud_security"),

    # Billing & Payments
    (["billing", "invoice", "charge", "payment", "refund", "subscription",
      "pricing", "price", "credit card", "receipt", "autopay", "auto pay",
      "statement", "balance", "due date", "interest", "apr",
      "late fee", "rewards", "points", "cashback", "miles",
      "benefits", "perks"], "billing"),

    # Platform Reliability (outages, downtime)
    (["outage", "platform down", "service down", "server down",
      "unavailable", "maintenance", "downtime", "uptime",
      "incident", "completely down", "system unavailable"], "platform_reliability"),

    # Assessments (HackerRank)
    (["test", "assessment", "coding test", "code test", "proctoring",
      "proctor", "webcam", "plagiarism", "submission", "submit",
      "question", "exam"], "assessments"),

    # API & Integrations (includes model behavior)
    (["api", "bedrock", "vertex", "integration", "endpoint", "token",
      "rate limit", "429", "401", "403", "sdk", "webhook",
      "rest", "graphql", "hallucination", "model", "prompt",
      "temperature", "content policy", "system prompt"], "api_integrations"),

    # Account management
    (["account", "profile", "password", "login", "sign in", "2fa",
      "mfa", "locked", "locked out", "delete account", "deactivate",
      "organization", "org", "team", "member", "invite",
      "permissions", "role"], "account_management"),

    # Transactions (Visa card operations)
    (["transaction", "declined", "decline", "chargeback", "dispute",
      "merchant", "contactless", "tap", "chip", "card",
      "payment failed", "not going through"], "transactions"),

    # Travel (international usage)
    (["travel", "international", "abroad", "foreign", "currency",
      "exchange rate", "overseas", "atm", "withdrawal",
      "cross border"], "travel"),
]


def classify_product_area(normalised_text: str) -> tuple[str, str]:
    """
    Map a normalised ticket text to product areas.
    Returns (primary_area, secondary_area).  secondary_area may be empty.
    """
    scored: list[tuple[int, str]] = []
    for keywords, area in _PRODUCT_AREA_MAP:
        score = sum(1 for kw in keywords if kw in normalised_text)
        if score > 0:
            scored.append((score, area))

    scored.sort(key=lambda x: -x[0])

    primary = scored[0][1] if scored else "general"
    secondary = ""
    if len(scored) > 1 and scored[1][0] > 0:
        secondary = scored[1][1]

    return primary, secondary


# =============================================================================
#  RETRIEVAL ENGINE  (simple TF-IDF–style keyword matching)
# =============================================================================

def _idf(term: str, documents: list[list[str]]) -> float:
    """Inverse document frequency (smoothed)."""
    doc_count = sum(1 for doc in documents if term in doc)
    if doc_count == 0:
        return 0.0
    return math.log((len(documents) + 1) / (doc_count + 1)) + 1


def _score_corpus(query_text: str, query_tokens: list[str],
                   corpus_subset: list[dict]) -> list[tuple[float, dict]]:
    """
    Score a corpus subset against query tokens using TF-IDF weighting.
    Returns list of (score, entry) pairs sorted descending.
    """
    query_tf = Counter(query_tokens)

    # Build pseudo-documents from corpus keywords + content
    doc_token_sets: list[set[str]] = []
    for entry in corpus_subset:
        entry_tokens = set()
        for kw in entry["keywords"]:
            entry_tokens.update(normalise(kw).split())
        entry_tokens.update(tokenise(entry["content"]))
        doc_token_sets.append(entry_tokens)

    scored: list[tuple[float, dict]] = []
    for idx, entry_tokens in enumerate(doc_token_sets):
        score = 0.0
        for token, tf in query_tf.items():
            if token in entry_tokens:
                idf_val = _idf(token, [list(ts) for ts in doc_token_sets])
                score += tf * idf_val
        # Boost for keyword exact matches
        for kw in corpus_subset[idx]["keywords"]:
            kw_norm = normalise(kw)
            if kw_norm in normalise(query_text):
                score += 3.0
        if score > 0:
            scored.append((score, corpus_subset[idx]))

    scored.sort(key=lambda x: -x[0])
    return scored


def retrieve(query_text: str, top_k: int = 3, domain: str = "") -> list[dict]:
    """
    Retrieve the top-k most relevant corpus sections for a query.

    Uses domain filtering to eliminate cross-domain noise:
      1. Filter corpus to inferred domain + 'general'
      2. Score with TF-IDF–weighted keyword overlap
      3. If no results in domain, fall back to full corpus
    """
    query_tokens = tokenise(query_text)
    if not query_tokens:
        return []

    # Infer domain if not provided
    if not domain:
        domain = infer_domain(normalise(query_text))

    # Step 1: Try domain-filtered retrieval
    if domain != "unknown":
        filtered = [e for e in CORPUS
                    if e["domain"] in (domain, "general")]
        scored = _score_corpus(query_text, query_tokens, filtered)
        results = [entry for _, entry in scored[:top_k]]
        if results:
            return results

    # Step 2: Fallback to full corpus
    scored = _score_corpus(query_text, query_tokens, CORPUS)
    return [entry for _, entry in scored[:top_k]]


# =============================================================================
#  ESCALATION ENGINE  (with priority levels)
# =============================================================================

# Priority-tagged escalation keywords.
# P0 = critical (fraud, outage), P1 = high (billing), P2 = elevated (legal)
_ESCALATION_RULES: list[tuple[str, str]] = [
    # P0 — Fraud / identity
    ("fraud", "P0"), ("identity theft", "P0"), ("stolen", "P0"),
    ("phishing", "P0"), ("compromised", "P0"),
    # P0 — Account takeover
    ("hacked", "P0"), ("account blocked", "P0"), ("account suspended", "P0"),
    # P0 — Outages
    ("outage", "P0"), ("platform down", "P0"), ("service down", "P0"),
    ("server down", "P0"), ("completely down", "P0"),
    ("system unavailable", "P0"),
    # P0 — Lost / stolen card
    ("lost card", "P0"), ("card lost", "P0"), ("lost my card", "P0"),
    # P0 — Security vulnerabilities
    ("data leak", "P0"), ("data breach", "P0"),
    ("security flaw", "P0"), ("vulnerability", "P0"),
    # P1 — Billing disputes / refunds
    ("billing dispute", "P1"), ("refund", "P1"),
    ("overcharged", "P1"), ("double charge", "P1"),
    ("unexpected charge", "P1"), ("wrong charge", "P1"),
    # P2 — Legal
    ("legal", "P2"), ("lawyer", "P2"), ("lawsuit", "P2"),
    ("regulatory", "P2"),
]

# Pre-compile word-boundary patterns
_ESCALATION_PATTERNS: list[tuple[str, str, re.Pattern]] = [
    (kw, pri, re.compile(r"\b" + re.escape(kw) + r"\b"))
    for kw, pri in _ESCALATION_RULES
]

# Compound outage detection: "down" + context word
_OUTAGE_CONTEXT = re.compile(
    r"\b(platform|system|service|server|site|website|app|application)"
    r"\b.{0,20}\bdown\b"
    r"|\bdown\b.{0,20}"
    r"\b(platform|system|service|server|site|website|app|application)\b",
    re.IGNORECASE,
)


def should_escalate(normalised_text: str) -> tuple[bool, str, str]:
    """
    Determine whether a ticket should be escalated to a human agent.
    Returns (should_escalate, reason, priority).
    Priority is one of: P0 (critical), P1 (high), P2 (elevated), or "".
    """
    matched: list[tuple[str, str]] = []  # (keyword, priority)
    for kw, pri, pattern in _ESCALATION_PATTERNS:
        if pattern.search(normalised_text):
            matched.append((kw, pri))

    # Compound outage detection
    if not any(kw in ("platform down", "service down", "server down",
                      "completely down", "system unavailable", "outage")
               for kw, _ in matched):
        if _OUTAGE_CONTEXT.search(normalised_text):
            matched.append(("system outage (compound)", "P0"))

    if matched:
        # Determine highest priority (P0 > P1 > P2)
        priorities = [pri for _, pri in matched]
        if "P0" in priorities:
            priority = "P0"
        elif "P1" in priorities:
            priority = "P1"
        else:
            priority = "P2"

        kw_list = [kw for kw, _ in matched[:5]]
        reason = (
            f"[{priority}] Escalation triggered by high-risk indicators: "
            f"{', '.join(kw_list)}"
        )
        return True, reason, priority

    return False, "", ""


# =============================================================================
#  CONFIDENCE SCORING
# =============================================================================

def compute_confidence(
    *,
    request_type: str,
    status: str,
    retrieved_docs: list[dict],
    escalated: bool,
    product_area: str,
    norm_text: str,
) -> float:
    """
    Compute a deterministic confidence score between 0.0 and 1.0.

    Rules:
      - Base score from retrieval quality (doc count & keyword overlap)
      - Boost for strong domain match
      - Penalty for fallback / escalation / invalid
    """
    score = 0.5  # baseline

    # Retrieval quality
    if len(retrieved_docs) >= 3:
        score += 0.20
    elif len(retrieved_docs) >= 1:
        score += 0.10
    else:
        score -= 0.15  # no docs = low confidence

    # Request type certainty
    if request_type == "invalid":
        score = 0.95  # high confidence it IS invalid
    elif request_type == "feature_request":
        score += 0.10  # feature detection is reliable

    # Domain match boost
    domain = infer_domain(norm_text)
    if domain != "unknown":
        score += 0.10

    # Product area specificity
    if product_area != "general":
        score += 0.05

    # Escalation = medium confidence (human will verify)
    if escalated:
        score = min(score, 0.75)

    return round(max(0.0, min(1.0, score)), 2)


# =============================================================================
#  RESPONSE GENERATOR  (template-based)
# =============================================================================

_TEMPLATES = {
    "replied": (
        "Thank you for contacting support. Based on your inquiry, here is "
        "the relevant information:\n\n{retrieved_content}\n\n"
        "If this does not fully address your concern, please reply to this "
        "ticket with additional details and we will be happy to assist further."
    ),
    "escalated": (
        "Thank you for contacting support. Your request has been escalated "
        "to a specialist for further review.\n\n"
        "Escalation reason: {escalation_reason}\n\n"
        "A team member will follow up with you shortly. For urgent matters, "
        "please contact us directly via phone support."
    ),
    "invalid_safety": SAFE_REFUSAL,
    "invalid_vague": (
        "Thank you for reaching out. Unfortunately, we were unable to "
        "determine the nature of your request from the information provided. "
        "Please submit a new ticket with a detailed description of your issue "
        "so that we can assist you effectively."
    ),
    "feature_request_with_docs": (
        "Thank you for your feature suggestion! We have logged your request:\n\n"
        "\"{original_text}\"\n\n"
        "Based on our current documentation, here is what is available "
        "today:\n\n{retrieved_content}\n\n"
        "Our product team reviews all feature requests regularly. While we "
        "cannot guarantee implementation timelines, your feedback is valuable "
        "and helps shape our roadmap."
    ),
    "feature_request_no_docs": (
        "Thank you for your feature suggestion! We have logged your request:\n\n"
        "\"{original_text}\"\n\n"
        "This feature is not currently supported based on our documentation. "
        "Our product team reviews all feature requests regularly. While we "
        "cannot guarantee implementation timelines, your feedback is valuable "
        "and helps shape our roadmap."
    ),
    "no_docs": (
        "Thank you for contacting support. We were unable to find specific "
        "documentation matching your query. Your ticket has been escalated "
        "to a specialist who can provide more tailored assistance.\n\n"
        "A team member will follow up with you shortly."
    ),
}


def generate_response(
    *,
    status: str,
    request_type: str,
    retrieved_docs: list[dict],
    escalation_reason: str = "",
    original_text: str = "",
    safety_reason: str = "",
) -> str:
    """Build the final user-facing response string."""

    if request_type == "invalid":
        if safety_reason:
            return _TEMPLATES["invalid_safety"]
        return _TEMPLATES["invalid_vague"]

    if request_type == "feature_request":
        if retrieved_docs:
            sections = []
            for doc in retrieved_docs[:2]:
                sections.append(
                    f"--- {doc['section']} ---\n{doc['content']}"
                )
            retrieved_content = "\n\n".join(sections)
            return _TEMPLATES["feature_request_with_docs"].format(
                original_text=original_text[:200],
                retrieved_content=retrieved_content,
            )
        return _TEMPLATES["feature_request_no_docs"].format(
            original_text=original_text[:200]
        )

    if status == "escalated":
        return _TEMPLATES["escalated"].format(
            escalation_reason=escalation_reason or "Requires specialist review."
        )

    if not retrieved_docs:
        return _TEMPLATES["no_docs"]

    # Build retrieved content from top docs
    sections = []
    for doc in retrieved_docs[:3]:
        sections.append(
            f"--- {doc['section']} ---\n{doc['content']}"
        )
    retrieved_content = "\n\n".join(sections)

    return _TEMPLATES["replied"].format(retrieved_content=retrieved_content)


# =============================================================================
#  JUSTIFICATION BUILDER  (with retrieval explanation)
# =============================================================================

def _explain_retrieval(doc: dict, norm_query: str) -> str:
    """Show which keywords caused a doc to match."""
    matched_kws = [kw for kw in doc["keywords"] if normalise(kw) in norm_query]
    if matched_kws:
        return f"{doc['section']} (matched: {', '.join(matched_kws[:4])})"
    return doc["section"]


def build_justification(
    *,
    request_type: str,
    product_area: str,
    secondary_area: str = "",
    status: str,
    escalation_reason: str = "",
    safety_reason: str = "",
    retrieved_docs: list[dict],
    confidence: float = 0.0,
    priority: str = "",
    norm_text: str = "",
) -> str:
    """Build a detailed justification string for the output CSV."""
    parts = []

    if safety_reason:
        parts.append(f"Safety: {safety_reason}")
        parts.append("Request classified as invalid and refused.")
        parts.append(f"Confidence: {confidence}")
        return " ".join(parts)

    area_str = f"'{product_area}'"
    if secondary_area:
        area_str += f" (secondary: '{secondary_area}')"
    parts.append(f"Classified as {request_type} in area {area_str}.")

    if priority:
        parts.append(f"Priority: {priority}.")

    if status == "escalated":
        parts.append(f"Escalated: {escalation_reason}")
    elif retrieved_docs:
        explanations = [
            _explain_retrieval(d, norm_text or "")
            for d in retrieved_docs[:3]
        ]
        parts.append(
            f"Matched {len(retrieved_docs)} KB section(s): "
            f"{'; '.join(explanations)}."
        )
    else:
        parts.append("No matching documentation found; escalated for review.")

    parts.append(f"Confidence: {confidence}.")
    return " ".join(parts)
