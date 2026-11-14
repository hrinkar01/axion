# classifier.py
from urllib.parse import unquote

def classify_request(path: str, query_params: str = "") -> str:
    """Classifies an incoming request based on path and query parameters."""
    target = unquote(f"{path}?{query_params}").lower()

    # 1. SQL Injection indicators
    sqli_signatures = ["union select", "' or 1=1", "sleep(", "--", "drop table"]
    for sig in sqli_signatures:
        if sig in target:
            return "SQL_INJECTION"

    # 2. Sensitive File & Secret Probing
    secret_files = [".env", ".git", ".aws", "wp-config", "id_rsa", "config.json"]
    for secret in secret_files:
        if secret in target:
            return "SECRET_PROBE"

    # 3. Path Traversal
    if "../" in target or "..\\" in target or "etc/passwd" in target:
        return "PATH_TRAVERSAL"

    # 4. Reconnaissance & Admin panels
    admin_panels = ["wp-admin", "phpmyadmin", "admin", "dashboard", "api/debug"]
    for panel in admin_panels:
        if panel in target:
            return "ADMIN_RECON"

    return "UNKNOWN_PROBE"