# 🛡️ AXION
### Autonomous AI Honeynet & Generative Cyber Deception Framework

<p align="center">
  <img src="https://img.shields.io/badge/Domain-AI%20Cyber%20Deception-blueviolet?style=for-the-badge&logo=shield" alt="AI Cybersecurity" />
  <img src="https://img.shields.io/badge/Architecture-Autonomous%20Honeynet-0052CC?style=for-the-badge&logo=docker" alt="Docker" />
  <img src="https://img.shields.io/badge/Defense-Adaptive%20Tarpit-red?style=for-the-badge&logo=fastapi" alt="FastAPI" />
  <img src="https://img.shields.io/badge/License-Apache%202.0-green?style=for-the-badge" alt="License" />
</p>

<p align="center">
  <strong>Turning adversarial reconnaissance into illusions while burning attacker compute at the edge.</strong>
</p>

---

## 📌 What is AXION?

Traditional firewalls and WAFs (like Cloudflare or AWS WAF) defend perimeters with static `403 Forbidden` responses. This **trains the attacker**: they mutate payloads, bypass rules, and learn your perimeter defenses.

**AXION inverts the battlefield through Active Deception:**
1. **Generative Illusions:** Replaces binary blocks with realistic server errors, fake `.env` files, and phantom database crashes synthesized via local AI (Ollama) or context-aware personas.
2. **Canary Honeytoken Seeding:** Seeds uniquely tracked decoy credentials (**AWS Keys**, **GitHub PATs**, **Stripe Secrets**, **OpenAI Keys**, **JWTs**) into responses, alerting you the instant an attacker attempts lateral movement.
3. **Adaptive Socket Tarpit:** Slow-streams responses byte-by-byte (1s per line) to automated scanners (*sqlmap*, *ffuf*, *Nuclei*), freezing their socket pools and burning their bandwidth.
4. **Anti-Denial-of-Wallet Cache:** Serves repeated botnet sweeps in **0ms at $0 cost** directly from an in-memory cache, completely neutralizing botnet CPU/token exhaustion.

---

## 🚀 How Companies Deploy AXION (Zero Production Risk)

### Path 1: The "Decoy Subdomain" (The 2-Minute Setup — Recommended ⭐)
Deploy AXION on a $5/mo VPS or cloud instance and point a decoy DNS record (e.g., `staging.yourdomain.com`, `api-dev.yourdomain.com`) to it.
```bash
docker compose up -d
```
* **Real website:** 100% untouched on your main domain with zero added latency or CSS risk.
* **Attackers:** Scan your DNS, discover the decoy staging subdomain, and expend their exploit tools into AXION's illusion tarpit.

---

### Path 2: The "1-Line App Middleware" (The Sentry Model)
Drop AXION directly into your existing FastAPI or Starlette application without DNS changes:
```python
from fastapi import FastAPI
from middleware import AxionShield

app = FastAPI()

# Add 1 line of middleware:
app.add_middleware(AxionShield, alert_webhook="https://discord.com/api/webhooks/...")
```
* **Normal users:** Visit `/products`, `/login`, or `/checkout` with **0ms added latency**.
* **Hostile scanners:** Probing `/.env` or injecting SQL are intercepted **before reaching your real app**, tarpitted, and logged.

---

## 💻 CLI Quickstart

Install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 1. Launch the Deception Gateway:
```bash
python cli.py start --port 8000
```

### 2. Launch the Real-Time Threat Intelligence Monitor:
```bash
python cli.py dashboard
```

### 3. Generate a Standalone Canary Honeytoken:
Plant a decoy key in your public GitHub repository or `.env.example`:
```bash
python cli.py token AWS_KEY --label "github_public_repo"
python cli.py token STRIPE_KEY --label "frontend_bundle"
```

---

## 🏗️ Architecture

```
                       [ Attacker / Automated Scanner (sqlmap, ffuf) ]
                                              │
                                              ▼
                       ┌──────────────────────────────────────────────┐
                       │ 1. Wildcard Deception Gateway (FastAPI)      │
                       └──────────────────────┬───────────────────────┘
                                              │
                                              ▼
                       ┌──────────────────────────────────────────────┐
                       │ 2. Heuristic Intent Classifier               │
                       │    (SQLi, Secret Probes, Path Traversal)     │
                       └──────────────────────┬───────────────────────┘
                                              │
                                              ▼
                       ┌──────────────────────────────────────────────┐
                       │ 3. In-Memory Anti-DoS Cache (0ms / $0 Cost)  │
                       └──────────────────────┬───────────────────────┘
                                              │
                       ┌──────────────────────┴───────────────────────┐
                       ▼                                              ▼
       ┌──────────────────────────────┐              ┌──────────────────────────────┐
       │ 4. AI Generative Engine      │              │ 5. Canary Honeytoken Vault   │
       │    (Ollama / Smart Persona)  │              │    (AWS, GitHub, Stripe Keys)│
       └──────────────┬───────────────┘              └──────────────┬───────────────┘
                      │                                             │
                      └──────────────────────┬──────────────────────┘
                                             │
                                             ▼
                       ┌──────────────────────────────────────────────┐
                       │ 6. Adaptive Socket Tarpit (Scanner Freezing) │
                       └──────────────────────┬───────────────────────┘
                                             │
                                             ▼
                       ┌──────────────────────────────────────────────┐
                       │ 7. Discord / Slack Real-Time Alert Engine    │
                       └──────────────────────────────────────────────┘
```

---

## 📜 License
Apache 2.0 License. Designed for defense.
