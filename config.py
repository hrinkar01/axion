"""AXION Configuration & Persona Settings."""

import os

# --- Service Persona Configuration ---
SERVER_NAME = "ApexFintech Internal Gateway"
SERVER_PERSONA = (
    "An internal staging microservice API built with Node.js, Express, "
    "and PostgreSQL 16 hosted on Ubuntu 22.04 LTS."
)
DEFAULT_SERVER_HEADER = "nginx/1.22.0 (Ubuntu)"

# --- AI Backend Configuration ---
# Options: "auto" (uses Ollama if reachable, else smart local synthesizer)
AI_PROVIDER = os.getenv("AXION_AI_PROVIDER", "auto")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

# --- Defense & Tarpit Settings ---
ENABLE_TARPIT = True
TARPIT_DELAY_SECONDS = 0.8        # Base delay per line for attack probes
TARPIT_MAX_HOLD_SECONDS = 15.0    # Hard cap per connection to prevent self-DoS
TARPIT_PER_IP_CONCURRENCY = 3     # Max concurrent tarpitted connections per IP
TARPIT_GLOBAL_CONCURRENCY = 50    # Global tarpit connection budget

# --- Cache Settings ---
CACHE_MAX_ENTRIES = 2000          # In-memory LRU cache capacity
CACHE_TTL_SECONDS = 300           # Cache entry TTL (5 minutes)
CACHE_MAX_BYTES = 10 * 1024 * 1024  # 10 MB memory cap

# --- Proxy & Networking ---
TRUSTED_PROXIES = {
    ip.strip()
    for ip in os.getenv("AXION_TRUSTED_PROXIES", "127.0.0.1,::1").split(",")
    if ip.strip()
}

# --- Classifier & Alerting ---
CLASSIFIER_THRESHOLD = 50         # Minimum score to intercept in middleware
ALERT_DEBOUNCE_SECONDS = 60.0     # Debounce window per (IP, path) for webhooks
