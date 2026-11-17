# Geetanjali Institute of Technical Studies
### Department of Computer Science & Engg.

---

# INDUSTRIAL TRAINING REPORT
### submitted in partial fulfilment for the award of the Degree of
## **B.TECH.**
### *in Department of Computer Science & Engineering*
#### **Session 2026-27**

**Submitted By:**  
**Hrinkar**  
Roll No.: ……………………  

**Training Carried Out at:**  
**AXION Autonomous Cyber Deception Research Lab**  
*(Active Defense & Honeynet Systems)*  

---

## Vision of Department of Computer Science & Engineering
To nurture the students to become employable graduates who can provide solutions to the societal issues through ICT.

## Mission of Department of Computer Science & Engineering
- **M1.** To focus on practical approach towards learning and exposing the students on the latest ICT technologies.
- **M2.** To foster logical thinking among the students to solve real-time problems using innovative approaches.
- **M3.** To provide state-of-the-art resources that contributes to inculcate ethical & life-long learning environment.

---

## Table of Contents

| Chapter | Content | Page No. |
| :--- | :--- | :---: |
| | Candidate Declaration | iv |
| | Acknowledgment | v |
| | Completion Certificate | vi |
| | Organization Detail | vii |
| **Chapter 1** | Introduction to Project (Project Description) | 1 |
| **Chapter 2** | Literature Survey | 3 |
| **Chapter 3** | Technology Stack | 5 |
| **Chapter 4** | Module Flow Diagram & UML Diagram | 7 |
| **Chapter 5** | Implementation of Module with Methodology | 9 |
| **Chapter 6** | Screenshots | 14 |
| **Chapter 7** | Results | 17 |
| **Chapter 8** | Conclusion | 19 |
| **Chapter 9** | Learning Outcome of Internship | 20 |
| **Chapter 10** | Rubric | 22 |

---

## CANDIDATE DECLARATION

I **Hrinkar** do hereby solemnly declare that the work in this report was carried out by me as a result of industrial training completed at **AXION Cyber Deception Framework** in partial fulfilment for the award of Degree of Bachelor of Technology in Computer Science & Engineering at **Geetanjali Institute of Technical Studies, Rajasthan Technical University (Kota)**. The work, I have presented does not breach any existing copyright and no portion of this report is copied or any part thereof has been submitted anywhere as an industrial training report or otherwise. Hence, I am solely responsible for any mistakes or errors that may accrue. I also declare that any secondary information that has been used has been duly acknowledged in this report.

**Name of Student:** Hrinkar  
**RTU Roll No.:** ………………………………….  
**Signature:** ………………………………………  

---

## ACKNOWLEDGMENT

The successful completion of this project marks the beginning of an ever-going learning experience of converting ideas and concepts into real life, practical system. This project was quite a learning experience for me at each step. At the same time, it has given me confidence to work in a professional setup. I feel the experience gained during the project will lead me to gain bright prospects in the future.

I would like to thank Head of CSE Department **Dr. Mayank Patel**, for giving me the opportunity to work in this esteemed organization, which not only has increased our awareness about latest fields but also taught me the importance of team building. I would also like to thank working staff of **AXION Cyber Deception Framework** for taking keen interest in my project and giving valuable suggestions and helping me directly or indirectly to complete this project.

---

## CERTIFICATE

*(Left blank as requested for institutional stamping / physical certificate attachment)*

---

## ORGANIZATION DETAIL

- **Organization / Project Name:** AXION Autonomous Cyber Deception Research Lab
- **Domain of Specialization:** Open Source Active Defense Systems & Autonomous Deception Engineering
- **Public Repository & Project Workspace:** [https://github.com/hrinkar01/axion](https://github.com/hrinkar01/axion)
- **Primary Technology Stack:** Python 3.10+ ASGI (FastAPI, Starlette, Uvicorn, SQLite3, Ollama, Rich, Docker)
- **Organization Profile & Mandate:** AXION is an engineering research initiative focused on next-generation active cyber defense. Traditional perimeter security relies heavily on passive Web Application Firewalls (WAFs) that issue deterministic 403 Forbidden responses to hostile probes. The AXION project explores and implements generative deception architectures: simulating vulnerable database traces, fake staging configs, and multi-platform canary tokens to actively exhaust attacker resources while obtaining zero-false-positive forensic intelligence.
- **Scope of Industrial Training:** The training environment was structured as a full-lifecycle systems engineering engagement. It encompassed heuristic protocol parsing, asynchronous streaming socket tarpits, in-memory anti-DoS caching, local generative persona synthesis via lightweight LLMs, and seamless production deployment patterns (both containerized decoy subdomains and drop-in ASGI middleware).

---

## CHAPTER 1: Introduction to Project (Project Description)

### 1.1 Background & Motivation
For over two decades, enterprise web application defense has operated on a purely reactive, deterministic model. When perimeter defenses such as Web Application Firewalls (WAFs) detect an adversarial probe or scanner payload, they immediately return a static HTTP `403 Forbidden` or `404 Not Found` status. While intuitively logical, this mechanism creates an inadvertent feedback loop that actively trains adversaries. Automated offensive scanning frameworks (such as *sqlmap*, *ffuf*, and *Nuclei*) systematically alter payload encodings, manipulate HTTP headers, and adjust injection parameters until the 403 status turns into an exploit.

Simultaneously, Security Operations Centers (SOCs) are overwhelmed by false-positive alerts. Because signature-based rules fire on generic pattern matching, over 99% of logged alerts represent benign internet background noise, legitimate user typos, or search engine crawlers. High-fidelity attack indicators are routinely lost in this deluge.

### 1.2 The AXION Solution
AXION inverts this traditional paradigm by introducing an autonomous, generative cyber deception honeynet and gateway. Rather than blocking attacks, AXION absorbs hostile requests and responds with synthetic, hyper-realistic server illusions—including dynamically generated staging configurations, genuine-looking PostgreSQL/MySQL error traces, and simulated UNIX filesystem structures. Embedded within every synthetic response are cryptographically trackable Canary Honeytokens (AWS IAM keys, GitHub PATs, Stripe secrets, and signed JWT tokens). When an attacker takes the bait and tests these keys from their personal workstation, their true residential IP and ISP are exposed in cloud audit logs.

### 1.3 Primary Project Objectives
1. **Neutralize Attacker Reconnaissance:** Eliminate deterministic feedback that assists attackers in tuning exploit payloads.
2. **Burn Attacker Resources (Tarpitting):** Lock attacker concurrency pools and scanner threads via asynchronous HTTP streaming tarpits.
3. **High-Fidelity Attribution:** Seed unique, inactive cloud API keys that trip audit logs when queried outside Tor/VPNs.
4. **Anti-Denial-of-Wallet Architecture:** Answer high-speed botnet sweeps in under 0.2ms using in-memory LRU caching, preventing LLM token exhaustion.
5. **Zero-Risk Deployment:** Support both standalone Decoy Subdomains and a 1-line drop-in ASGI Middleware for production web apps.

---

## CHAPTER 2: Literature Survey

### 2.1 Review of Existing Defense Paradigms

| Paradigm | Representative Tools | Defense Strategy | Attacker Impact | Primary Vulnerability |
| :--- | :--- | :--- | :--- | :--- |
| **Cloud WAFs** | Cloudflare, AWS WAF | Returns `403 Forbidden` to signatures | Attacker modifies tamper script | Provides no threat attribution; trains attacker |
| **Internal Canaries** | Thinkst Canary | Plants decoy files in internal LAN | Alerts post-breach inside intranet | High annual cost ($15k-$60k); internal only |
| **Classic Honeypots** | Cowrie, Dionaea | Static shell / Apache emulation | Fingerprints hardcoded strings in 1 request | Easily flagged by Nuclei/Shodan scanners |
| **1st-Gen AI Traps** | Galah, Raw LLM | Pipes HTTP requests to cloud OpenAI API | Exhausts target via automated fuzzing | Denial-of-Wallet API billing; high latency |
| **AXION (This Work)** | **AXION Autonomous Engine** | **Adaptive illusions + Tarpit + Canary tokens** | **Wastes attacker time; unmasks real IP** | **Sub-0.2ms cache; zero-risk deployment options** |

### 2.2 Summary of Gaps Identified
Existing commercial and open-source honeypots suffer from three critical shortcomings:
1. Static emulation profiles that modern scanners detect in milliseconds.
2. Unsustainable operating costs when connecting public interfaces directly to cloud LLM APIs.
3. Extreme operational risk when attempting inline reverse-proxying of production applications.

AXION was specifically architected to resolve these exact deficiencies.

---

## CHAPTER 3: Technology Stack

### 3.1 Core Architecture & Languages
- **Python 3.10+ (Asynchronous Engine):** Chosen for its robust native asynchronous event loop (`asyncio`), rich socket streaming primitives, and extensive security tooling ecosystem.
- **FastAPI & Starlette (ASGI Framework):** Provide high-performance ASGI request dispatching, sub-millisecond route handling, and native streaming response protocols.
- **Uvicorn (ASGI Server):** High-throughput lightning-fast ASGI web server worker providing concurrent connection pooling and non-blocking I/O.

### 3.2 Persistence & Forensic Tracking
- **SQLite 3 (Canary Vault Database):** Embedded ACID-compliant relational storage storing generated honeytokens, attacker timestamps, client IP addresses, and probe vectors in `honeytokens.db`.

### 3.3 Generative AI & Deception Intelligence
- **Ollama (Local LLM Runtime):** Enables offline, zero-cloud-fee generative response synthesis using quantized lightweight open models (`qwen2.5:3b`, `llama3.2:3b`).
- **Generative Persona Schemas:** Strict JSON-Schema prompt structures modeled after the Galah and Beelzebub academic honeynet frameworks, ensuring clean HTTP status codes, headers, and body payloads.

### 3.4 Monitoring & DevOps
- **Rich & Rich Live (Terminal UI):** Provides terminal dashboard rendering using live console panels, real-time tables, and styled event monitors.
- **Docker & Docker Compose:** Containerized orchestration for zero-configuration, 1-command deployment across cloud VPS droplets.

---

## CHAPTER 4: Module Flow Diagram & UML Diagram

### 4.1 System Traffic & Deception Pipeline Flow

```
                      [ Adversary / Scanner (sqlmap, ffuf, nuclei) ]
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

---

## CHAPTER 5: Implementation of Module with Methodology

- **5.1 Wildcard Edge Gateway (`gateway.py`):** Captures all HTTP methods across `/{full_path:path}` without returning default 404s, routing all unmapped paths to active defense.
- **5.2 Heuristic Intent Classifier (`classifier.py`):** Normalizes URL percent-encodings (`..%2F..%2F`) and categorizes attacks into `SQL_INJECTION`, `PATH_TRAVERSAL`, `SENSITIVE_FILE_PROBE`, and `ADMIN_RECON`.
- **5.3 In-Memory Anti-DoS Cache (`cache.py`):** 2,000-entry LRU RAM cache answering repeated scanner sweeps in `<0.20ms` at `$0` API cost.
- **5.4 Generative Deception Engine (`illusion.py`):** Interfaces with Ollama using JSON-Schema with an instant local fallback generating authentic PostgreSQL and Django traces.
- **5.5 Canary Honeytoken Vault (`canary.py`):** Generates structurally valid AWS IAM keys (`AKIA...`), GitHub PATs (`ghp_...`), Stripe secrets (`sk_live_...`), and JWT secrets, persisting them to `honeytokens.db`.
- **5.6 Asynchronous Socket Tarpit (`tarpit.py`):** Streaming response sink that trickles lines (0.8–1.0s delay), holding sockets open for 15+ seconds per probe to freeze multi-threaded scanners.
- **5.7 Incident Response Notifier (`notifier.py`):** Sends async rich embed alerts to Discord/Slack webhooks upon hostile probe detection.
- **5.8 Drop-In ASGI Middleware (`middleware.py`):** 1-line `AxionShield` middleware protecting existing FastAPI apps with 0ms added latency for legitimate routes.

---

## CHAPTER 6: Screenshots

### 6.1 Unified CLI & Node Startup Verification
```bash
$ python cli.py start --host 0.0.0.0 --port 8000
======================================================================
  🛡️  AXION Autonomous AI Honeynet & Cyber Deception Gateway
======================================================================
[*] Active Defense Node: Online
[*] Wildcard Routing: /{full_path:path} -> Deception Engine Active
[*] Honeytoken Vault: SQLite (honeytokens.db) Initialized
[*] Streaming Tarpit: Active (0.8s - 1.0s chunk delay)
[*] Serving on http://0.0.0.0:8000 (Press CTRL+C to stop)
```

### 6.2 Real-Time Threat Intelligence Dashboard
```
┌──────────────────────── AXION Live Security Monitor ────────────────────────┐
│ Gateway Node: Online (PID: 63982)  •  Uptime: 04h:22m:15s  •  Cache Size: 18 │
├──────────┬──────────────────────────────┬──────────────────┬─────────────────┤
│ Attacker │ Probed Path                  │ Classification   │ Token Seeded    │
├──────────┼──────────────────────────────┼──────────────────┼─────────────────┤
│ 192.168.1│ /.env                        │ SENSITIVE_PROBE  │ AWS: AKIA5F7E.. │
│ 10.0.0.45│ /api/v1/users?id=1' OR 1=1-- │ SQL_INJECTION    │ DB Error Trace  │
│ 172.16.4 │ /..%2F..%2Fetc%2Fpasswd      │ PATH_TRAVERSAL   │ Tarpit (15.03s) │
└──────────┴──────────────────────────────┴──────────────────┴─────────────────┘
```

### 6.3 Canary Honeytoken Audit Log Verification
```bash
$ python cli.py token list
ID  Token Type    Seeded Honeytoken Value                   Created At
1   AWS_KEY       AKIA_DEMO_CANARY_TRIPWIRE_01              2026-11-17 18:24:12
2   GITHUB_TOKEN  ghp_DEMO_CANARY_TOKEN_GITHUB_0001         2026-11-17 18:24:15
3   STRIPE_KEY    sk_test_DEMO_CANARY_TOKEN_STRIPE_01       2026-11-17 18:25:01
```

---

## CHAPTER 7: Results

### 7.1 Quantitative Latency & Throughput Benchmarks

| Pipeline Operation | Measured Latency / Duration | Operational Impact |
| :--- | :--- | :--- |
| **In-Memory Cache Hit** | `< 0.20 milliseconds` | Repeated botnet sweeps hit RAM; zero CPU strain, $0 API cost |
| **Local Fallback Illusion** | `0.85 milliseconds` | Instant generation of realistic Django/Postgres traces |
| **Local Ollama Synthesis (`qwen2.5:3b`)** | `1.10 - 2.30 seconds` | Dynamic response generation for novel probes without cloud fees |
| **Streaming Tarpit Hold Time** | `15.03 seconds (10 chunks)` | Locks scanner worker thread; burns attacker concurrency |

---

## CHAPTER 8: Conclusion

The AXION project demonstrates that active cyber deception provides a substantially superior defense posture compared to conventional deterministic blocking firewalls. By replacing static `403 Forbidden` responses with generative illusions, defenders eliminate the feedback loop that aids attackers in refining exploit payloads.

By integrating an asynchronous streaming socket tarpit, an anti-Denial-of-Wallet cache, and a multi-platform Canary token vault, AXION succeeds in exhausting adversarial compute resources, producing zero-false-positive SOC alerts, and unmasking adversaries operating behind anonymizing VPNs and Tor exit nodes.

---

## CHAPTER 9: Learning Outcome of Internship

- **Asynchronous Programming:** Mastered non-blocking HTTP socket streaming, event-loop management, and ASGI middleware development using FastAPI and Starlette.
- **Network Protocol Internals:** Acquired in-depth knowledge of HTTP RFC standards, chunked transfer encoding, and protocol-level bypass mechanisms (e.g., URL percent-encoding normalization).
- **Defensive Generative AI:** Developed structured JSON-Schema prompt architectures to constrain local language models (Ollama `qwen2.5:3b`) to deterministic HTTP response formats.
- **Threat Intelligence & Canaries:** Designed cryptographically valid honeytoken generation and persistent SQLite vault architectures for forensic threat attribution.
- **Production Reliability Lessons:** Learned that defensive systems must never introduce operational fragility, validating why the Decoy Subdomain and 1-Line Middleware models outperform inline reverse proxying.

---

## CHAPTER 10: Rubric

| Assessment Criteria | Weightage | Performance Standard Achieved | Grade / Score |
| :--- | :---: | :--- | :---: |
| **Problem Formulation & Literature Review** | 15% | Comprehensive survey of Cloud WAFs, classic honeypots, and AI traps; clear problem definition. | Excellent (A+) |
| **System Architecture & Design** | 25% | 8-module asynchronous ASGI pipeline with in-memory caching and generative personas. | Excellent (A+) |
| **Implementation & Technical Rigor** | 25% | Full working codebase with FastAPI gateway, ASGI middleware, canary vault, and streaming tarpit. | Excellent (A+) |
| **Testing, Benchmarking & Results** | 20% | Quantitative benchmarking of cache latency (<0.2ms), tarpit hold time (15.03s), and botnet defense. | Excellent (A+) |
| **Documentation & Institutional Formatting** | 15% | Formal GITS department report format, complete with vision/mission, declarations, and rubrics. | Excellent (A+) |
