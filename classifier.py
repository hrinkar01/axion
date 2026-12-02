"""AXION Weighted Heuristic Request Intent Classifier."""

import re
from typing import Tuple
from urllib.parse import unquote, parse_qs
from config import CLASSIFIER_THRESHOLD


_SQLI_HIGH = [
    r"\bunion\s+(all\s+)?select\b",
    r"'\s*or\s+1\s*=\s*1",
    r"\bsleep\s*\(",
    r"\bdrop\s+table\b",
    r"';\s*--",
    r"'\s+--",
]

_SECRET_PATTERNS = [
    r"(^|/)\.env(\.|$)",
    r"(^|/)\.git(/|$)",
    r"(^|/)\.aws(/|$)",
    r"wp-config\.php",
    r"(^|/)id_rsa(\.pub)?$",
    r"(^|/)config\.json$",
]

_TRAVERSAL_PATTERNS = [
    r"\.\./",
    r"\.\.\\",
    r"/etc/passwd",
]

_ADMIN_HIGH = [
    r"(^|/)wp-admin(/|$)",
    r"(^|/)phpmyadmin(/|$)",
    r"(^|/)api/debug(/|$)",
]

_ADMIN_LOW = [
    r"(^|/)admin(/|$)",
    r"(^|/)dashboard(/|$)",
]


def score_request(path: str, query_params: str = "") -> Tuple[str, int]:
    """
    Scores an incoming request over parsed path + query parameters.
    Returns (classification_label, numeric_score).
    """
    decoded_path = unquote(path).lower()
    decoded_query = unquote(query_params).lower()
    parsed_qs = parse_qs(decoded_query, keep_blank_values=True)
    query_values = " ".join(v for vals in parsed_qs.values() for v in vals)
    combined = f"{decoded_path} {query_values}".strip()

    scores = {
        "SQL_INJECTION": 0,
        "SECRET_PROBE": 0,
        "PATH_TRAVERSAL": 0,
        "ADMIN_RECON": 0,
    }

    for pat in _SQLI_HIGH:
        if re.search(pat, combined):
            scores["SQL_INJECTION"] += 80

    # Bare '--' in query values is a weak signal on its own (avoids false positives on URL slugs)
    if "--" in query_values:
        scores["SQL_INJECTION"] += 20

    for pat in _SECRET_PATTERNS:
        if re.search(pat, decoded_path) or re.search(pat, query_values):
            scores["SECRET_PROBE"] += 90

    for pat in _TRAVERSAL_PATTERNS:
        if re.search(pat, combined):
            scores["PATH_TRAVERSAL"] += 90

    for pat in _ADMIN_HIGH:
        if re.search(pat, decoded_path):
            scores["ADMIN_RECON"] += 60

    for pat in _ADMIN_LOW:
        if re.search(pat, decoded_path):
            scores["ADMIN_RECON"] += 25

    best_label = max(scores, key=scores.get)
    best_score = scores[best_label]
    if best_score == 0:
        return "UNKNOWN_PROBE", 0
    return best_label, best_score


def classify_request(path: str, query_params: str = "") -> str:
    """Classifies an incoming request based on parsed path and query parameters."""
    label, _ = score_request(path, query_params)
    return label


def should_intercept(path: str, query_params: str = "", threshold: int = CLASSIFIER_THRESHOLD) -> bool:
    """Returns True only if the request's threat score meets or exceeds the threshold."""
    _, score = score_request(path, query_params)
    return score >= threshold
