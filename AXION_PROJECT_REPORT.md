# A SYNOPSIS of MINOR PROJECT on
# AXION: Autonomous AI Honeynet & Generative Cyber Deception Framework

**Submitted by:**  
**Hrinkar (RTU Roll No.: ……………………)**  
**Hiral (RTU Roll No.: ……………………)**  

| Project Guide | Head of Department |
| :--- | :--- |
| **Dr. Ruchi Vyas** | **Dr. Mayank Patel** |

---

**Geetanjali Institute of Technical Studies, Dabok , Udaipur (Raj.)**  
**Department of Computer Science and Engineering**  
**October 2026**  

---

## Problem Statement:
Modern enterprise web application security relies almost exclusively on passive, deterministic defense mechanisms. When traditional perimeter systems like Web Application Firewalls (Cloudflare, AWS WAF) detect an adversarial probe or automated scanner, they immediately issue static HTTP `403 Forbidden` or `404 Not Found` responses. In practice, this binary rejection acts as a free, automated test harness for attackers: offensive tools like *sqlmap*, *ffuf*, and *Nuclei* systematically mutate encodings, manipulate headers, and adjust SQL injection comments until a rule bypass is achieved. The defender pays for the compute that trains the attacker's exploit.

Simultaneously, existing deceptive alternatives suffer from critical operational flaws: (1) legacy honeypots like Cowrie and Dionaea rely on hardcoded templates that vulnerability scanners fingerprint and evade in under 300ms; (2) first-generation AI honeypots forward raw traffic to cloud LLMs (GPT-4), creating catastrophic "Denial-of-Wallet" API bills under botnet sweeps; (3) attribution fails completely because attackers operate behind Tor exit nodes or commercial VPNs; and (4) inline reverse-proxying of live applications breaks modern frontend chunk loading and CORS configurations. There is a critical need for an autonomous, zero-risk active deception system that exhausts attacker compute while obtaining zero-false-positive forensic attribution.

---

## Brief Description:
AXION is an autonomous AI cyber deception honeynet and gateway framework built on Python 3.10+ ASGI. It fundamentally inverts the traditional perimeter defense paradigm by replacing predictable firewall rejection with hyper-realistic, generative server illusions. When an adversary probes for sensitive files (e.g., `/.env`), attempts SQL injection, or executes directory traversal, AXION absorbs the probe and returns a convincing HTTP `200 OK` containing realistic database error traces, fake staging configs, and fabricated UNIX environments.

Crucially, AXION incorporates four defensive innovations: (1) an **Asynchronous Socket Tarpit** that streams responses line-by-line over 15+ seconds to exhaust attacker concurrency pools; (2) a **Canary Honeytoken Vault** that seeds structurally valid, dormant cloud credentials (AWS IAM, GitHub PAT, Stripe, OpenAI, JWT) into responses—when the attacker tests these stolen keys from their personal workstation, AWS CloudTrail or GitHub audit logs capture their true residential ISP IP and hardware fingerprint; (3) an **In-Memory Anti-DoS Cache** serving repeated botnet sweeps in `<0.20ms` at `$0` cost; and (4) dual **zero-risk deployment options**—either as an isolated Decoy Subdomain (Docker) or as a 1-line ASGI Middleware (`AxionShield`) for production apps.

---

## Methodology:
AXION processes incoming adversarial reconnaissance through an eight-phase asynchronous pipeline:

```
                    [ Attacker / Automated Scanner (sqlmap, ffuf) ]
                                           │
                                           ▼
                    ┌──────────────────────────────────────────────┐
                    │ 1. Edge Wildcard Gateway (gateway.py)        │
                    └──────────────────────┬───────────────────────┘
                                           │
                                           ▼
                    ┌──────────────────────────────────────────────┐
                    │ 2. Heuristic Intent Classifier               │
                    │    (classifier.py)                           │
                    └──────────────────────┬───────────────────────┘
                                           │
                                           ▼
                    ┌──────────────────────────────────────────────┐
                    │ 3. In-Memory Anti-DoS Cache (cache.py)       │
                    │    (<0.2ms latency / $0 cost)                │
                    └──────────────────────┬───────────────────────┘
                                           │
                    ┌──────────────────────┴───────────────────────┐
                    ▼                                              ▼
    ┌──────────────────────────────┐              ┌──────────────────────────────┐
    │ 4. Generative AI Engine      │              │ 5. Multi-Service Canary Vault│
    │    (illusion.py via Ollama)  │              │    (canary.py)               │
    └──────────────┬───────────────┘              └──────────────┬───────────────┘
                   │                                             │
                   └──────────────────────┬──────────────────────┘
                                          │
                                          ▼
                    ┌──────────────────────────────────────────────┐
                    │ 6. Asynchronous Socket Tarpit (tarpit.py)    │
                    └──────────────────────┬───────────────────────┘
                                          │
                                          ▼
                    ┌──────────────────────────────────────────────┐
                    │ 7. Incident Response Notifier (notifier.py)  │
                    │    (Discord / Slack Webhook Alerts)          │
                    └──────────────────────┬───────────────────────┘
                                          │
                                          ▼
                    ┌──────────────────────────────────────────────┐
                    │ 8. Real-Time Threat Dashboard (dashboard.py) │
                    │    (Rich Terminal UI Monitor)                │
                    └──────────────────────────────────────────────┘
```

- **Phase 1: Ingestion —** Edge Wildcard Gateway (`gateway.py`) captures all HTTP verbs across `/{full_path:path}` without throwing default 404s.
- **Phase 2: Classification —** Heuristic Classifier (`classifier.py`) normalizes URL percent-encodings (preventing `..%2F` traversal bypasses) and categorizes attacks into `SQL_INJECTION`, `PATH_TRAVERSAL`, `SENSITIVE_FILE_PROBE`, and `ADMIN_RECON`.
- **Phase 3: Caching —** In-Memory Anti-DoS Cache (`cache.py`) checks a 2,000-entry LRU store; repeated botnet sweeps return cached illusions in `<0.20ms` from RAM.
- **Phase 4: Illusion Synthesis —** Generative Persona Engine (`illusion.py`) prompts local Ollama (`qwen2.5:3b`) with Galah/Beelzebub JSON schemas, or invokes instant fallback personas (PostgreSQL errors, Django traces, Apache configs).
- **Phase 5: Canary Tripwires —** Canary Honeytoken Vault (`canary.py`) generates authentic credentials (AWS IAM, GitHub PAT, Stripe, OpenAI, JWT) and logs them into `honeytokens.db`.
- **Phase 6: Resource Sinking —** Socket Tarpit (`tarpit.py`) streams response chunks with an asynchronous delay (0.8–1.0s), holding the socket open for 15+ seconds per probe to lock scanner worker threads.
- **Phase 7: Real-Time Alerting —** Incident Notifier (`notifier.py`) dispatches rich webhook embeds to Slack/Discord with probe details and seeded canary keys.
- **Phase 8: Production Shielding —** Drop-in ASGI Middleware (`middleware.py`) allows existing web apps to intercept hostile 404s while passing legitimate customer routes (`/products`) with 0ms added overhead.

---

## Hardware and Software Requirements:
- **Software Requirements:** Python 3.10+, FastAPI (ASGI Framework), Starlette, Uvicorn (ASGI Worker Server), SQLite 3, Ollama Runtime (Local quantized models: `qwen2.5:3b`, `llama3.2:3b`), Rich & Typer (CLI & Dashboard), Docker Engine 24+ & Docker Compose.
- **Operating Environment:** Linux (Ubuntu 22.04 LTS, Debian 12), macOS (Apple Silicon / Intel), or containerized cloud host.
- **Minimum Hardware (Edge Decoy Node):** 1 vCPU, 1 GB RAM, 5 GB SSD storage, 1 Gbps network interface (capable of sustaining 5,000+ cached requests/min).
- **Recommended Hardware (With Local LLM):** 4 vCPU, 8 GB RAM, NVIDIA GPU (CUDA) or Apple Silicon Metal acceleration (for sub-second local LLM synthesis).

---

## Individual Project Contribution:
The AXION project was developed collaboratively with clear division of responsibilities across the AI and systems engineering domains:

### Hiral — AI & Generative Deception Lead:
- **Generative AI & Persona Synthesis:** Integrated Ollama local inference runtime (`qwen2.5:3b`, `llama3.2:3b`) using strict JSON-Schema prompt structures (`illusion.py`) to produce structured HTTP status codes, headers, and deceptive bodies.
- **Prompt Engineering & Deceptive Scenarios:** Authored context-aware system prompts and realistic deceptive personas that simulate vulnerable web applications (PostgreSQL/MySQL database error traces, Django debug stack traces, and UNIX configuration files).
- **Local Fallback Synthesis:** Engineered the instant pre-rendered persona fallback mechanism ensuring sub-millisecond responses when local models are offline or under heavy load.
- **Deceptive Fidelity Evaluation:** Evaluated and benchmarked generative response realism against offensive LLM penetration frameworks (PentestGPT, AutoGPT) to prevent AI honeypot fingerprinting.

### Hrinkar — Systems Architecture & Security Infrastructure Lead:
- **Architecture & Conceptual Design:** Formulated the "Deception over Rejection" paradigm, analyzing flaws in Cloudflare WAF and classic honeypots, and conceptualized the hybrid architecture combining generative personas, canary tokens, and socket tarpits.
- **Core Network & Gateway Engine:** Authored the high-concurrency Python ASGI codebase: developed the wildcard gateway (`gateway.py`) and the 1-line zero-overhead drop-in ASGI middleware (`AxionShield` in `middleware.py`).
- **Heuristic Intent Classification:** Built `classifier.py` with URL-normalization and percent-encoding decoding to prevent path traversal bypasses (`..%2F`).
- **Socket Tarpit & Anti-DoS Caching:** Engineered the asynchronous chunked streaming tarpit (`tarpit.py`) achieving 15.03-second scanner hold times, and designed the in-memory LRU cache (`cache.py`) providing sub-0.2ms latency to defeat Denial-of-Wallet botnet sweeps.
- **Canary Honeytoken Vault:** Implemented `canary.py`, generating authentic AWS IAM keys, GitHub PATs, Stripe keys, OpenAI keys, and JWT tokens, alongside relational schema persistence in SQLite 3 (`honeytokens.db`).
- **DevOps, CLI & Live Monitoring:** Built the unified Typer CLI (`cli.py`), developed the live terminal dashboard with `rich.live` (`dashboard.py`), configured async Discord/Slack alerting (`notifier.py`), and containerized the system with Docker and Docker Compose.
- **Benchmarking & Empirical Verification:** Conducted offensive security benchmarks using `sqlmap` and `ffuf` against isolated cloud nodes to validate tarpit thread exhaustion, cache throughput, and attribution reliability.
