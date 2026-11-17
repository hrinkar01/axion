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
TARPIT_DELAY_SECONDS = 0.8  # Delay per line for attack probes
CACHE_MAX_ENTRIES = 2000    # In-memory LRU cache capacity

