#!/usr/bin/env python3
"""
Builds the official GITS Minor Project Synopsis Report for AXION
in the exact template format requested:
- Page 1: Official Front Cover (Project Guide: Dr. Ruchi Vyas, HOD: Dr. Mayank Patel, GITS Logo, Submitted by Hrinkar)
- Page 2+: The exact 5 standard sections:
    1. Problem Statement:
    2. Brief Description:
    3. Methodology:
    4. Hardware and Software Requirements:
    5. Individual Project Contribution:
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_background(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_table_borders(table, color="D1D5DB", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'  <w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_code_block(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, "F9FAFB")
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>\n'
        f'  <w:left w:val="single" w:sz="18" w:space="0" w:color="1F4E79"/>\n'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>\n'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>\n'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>\n'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def build_synopsis():
    doc = docx.Document()
    
    # 1.0 inch margins all sides
    section = doc.sections[0]
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    
    # Clean header/footer matching template
    header = section.header
    header.is_linked_to_previous = False
    header.paragraphs[0].text = ""
    
    footer = section.footer
    footer.is_linked_to_previous = False
    footer.paragraphs[0].text = ""

    def add_p(text, bold_prefix=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=6, line_spacing=1.2):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        if bold_prefix:
            b_run = p.add_run(bold_prefix)
            b_run.font.name = "Times New Roman"
            b_run.font.size = Pt(11.5)
            b_run.bold = True
            b_run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11.5)
        run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
        return p

    def add_section_header(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(title)
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run.bold = True
        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        return p

    # =========================================================================
    # PAGE 1: TITLE / FRONT COVER PAGE (Exact match to template screenshot)
    # =========================================================================
    p_a = doc.add_paragraph()
    p_a.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_a.paragraph_format.space_before = Pt(0)
    p_a.paragraph_format.space_after = Pt(4)
    r_a = p_a.add_run("A")
    r_a.font.name = "Times New Roman"
    r_a.font.size = Pt(14)
    r_a.bold = True

    p_syn = doc.add_paragraph()
    p_syn.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_syn.paragraph_format.space_before = Pt(2)
    p_syn.paragraph_format.space_after = Pt(4)
    r_syn = p_syn.add_run("SYNOPSIS")
    r_syn.font.name = "Times New Roman"
    r_syn.font.size = Pt(16)
    r_syn.bold = True

    p_of = doc.add_paragraph()
    p_of.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_of.paragraph_format.space_before = Pt(2)
    p_of.paragraph_format.space_after = Pt(4)
    r_of = p_of.add_run("of")
    r_of.font.name = "Times New Roman"
    r_of.font.size = Pt(13)

    p_min = doc.add_paragraph()
    p_min.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_min.paragraph_format.space_before = Pt(2)
    p_min.paragraph_format.space_after = Pt(4)
    r_min = p_min.add_run("MINOR PROJECT")
    r_min.font.name = "Times New Roman"
    r_min.font.size = Pt(16)
    r_min.bold = True

    p_on = doc.add_paragraph()
    p_on.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_on.paragraph_format.space_before = Pt(2)
    p_on.paragraph_format.space_after = Pt(8)
    r_on = p_on.add_run("on")
    r_on.font.name = "Times New Roman"
    r_on.font.size = Pt(13)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(16)
    r_title = p_title.add_run("AXION: Autonomous AI Honeynet & Generative Cyber Deception Framework")
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(15)
    r_title.bold = True
    r_title.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    # Logo in center
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(8)
    p_logo.paragraph_format.space_after = Pt(16)
    if os.path.exists("gits_logo.jpg"):
        p_logo.add_run().add_picture("gits_logo.jpg", width=Inches(1.8))

    # Submitted by
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(8)
    p_sub.paragraph_format.space_after = Pt(4)
    r_sub = p_sub.add_run("Submitted by")
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(13)
    r_sub.italic = True
    r_sub.bold = True

    p_name = doc.add_paragraph()
    p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_name.paragraph_format.space_before = Pt(2)
    p_name.paragraph_format.space_after = Pt(20)
    r_n1 = p_name.add_run("Hrinkar (RTU Roll No.: ……………………)\n")
    r_n1.font.name = "Times New Roman"
    r_n1.font.size = Pt(12)
    r_n1.bold = True
    r_n2 = p_name.add_run("Hiral (RTU Roll No.: ……………………)")
    r_n2.font.name = "Times New Roman"
    r_n2.font.size = Pt(12)
    r_n2.bold = True

    # Guide & HOD table
    guide_table = doc.add_table(rows=1, cols=2)
    guide_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    guide_table.autofit = False
    
    cell_left = guide_table.cell(0, 0)
    cell_right = guide_table.cell(0, 1)
    cell_left.width = Inches(3.25)
    cell_right.width = Inches(3.25)
    
    pl = cell_left.paragraphs[0]
    pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    rl1 = pl.add_run("Project Guide\n")
    rl1.font.name = "Times New Roman"
    rl1.font.size = Pt(12)
    rl1.bold = True
    rl2 = pl.add_run("Dr. Ruchi Vyas")
    rl2.font.name = "Times New Roman"
    rl2.font.size = Pt(12)
    rl2.bold = True

    pr = cell_right.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rr1 = pr.add_run("Head of Department\n")
    rr1.font.name = "Times New Roman"
    rr1.font.size = Pt(12)
    rr1.bold = True
    rr2 = pr.add_run("Dr. Mayank Patel")
    rr2.font.name = "Times New Roman"
    rr2.font.size = Pt(12)
    rr2.bold = True

    # Horizontal divider rule
    p_rule = doc.add_paragraph()
    p_rule.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_rule.paragraph_format.space_before = Pt(12)
    p_rule.paragraph_format.space_after = Pt(8)
    r_rule = p_rule.add_run("____________________________________________________")
    r_rule.font.name = "Times New Roman"
    r_rule.font.size = Pt(12)
    r_rule.bold = True

    # Institutional Footer
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(4)
    p_inst.paragraph_format.space_after = Pt(0)
    p_inst.paragraph_format.line_spacing = 1.2
    
    ri1 = p_inst.add_run("Geetanjali Institute of Technical Studies, Dabok , Udaipur (Raj.)\n")
    ri1.font.name = "Times New Roman"
    ri1.font.size = Pt(12)
    ri1.bold = True
    
    ri2 = p_inst.add_run("Department of Computer Science and Engineering\n")
    ri2.font.name = "Times New Roman"
    ri2.font.size = Pt(12)
    ri2.bold = True
    
    ri3 = p_inst.add_run("October 2026")
    ri3.font.name = "Times New Roman"
    ri3.font.size = Pt(11)
    ri3.bold = True

    # Page Break to start Synopsis Body
    doc.add_page_break()

    # =========================================================================
    # PAGE 2: SYNOPSIS BODY (Exact 5 Headers)
    # =========================================================================

    # 1. Problem Statement:
    add_section_header("Problem Statement:")
    add_p(
        "Modern enterprise web application security relies almost exclusively on passive, deterministic defense mechanisms. "
        "When traditional perimeter systems like Web Application Firewalls (Cloudflare, AWS WAF) detect an adversarial probe or automated scanner, "
        "they immediately issue static HTTP 403 Forbidden or 404 Not Found responses. In practice, this binary rejection acts as a free, "
        "automated test harness for attackers: offensive tools like sqlmap, ffuf, and Nuclei systematically mutate encodings, manipulate headers, "
        "and adjust SQL injection comments until a rule bypass is achieved. The defender pays for the compute that trains the attacker's exploit."
    )
    add_p(
        "Simultaneously, existing deceptive alternatives suffer from critical operational flaws: (1) legacy honeypots like Cowrie and Dionaea rely on "
        "hardcoded templates that vulnerability scanners fingerprint and evade in under 300ms; (2) first-generation AI honeypots forward raw traffic "
        "to cloud LLMs (GPT-4), creating catastrophic 'Denial-of-Wallet' API bills under botnet sweeps; (3) attribution fails completely because attackers "
        "operate behind Tor exit nodes or commercial VPNs; and (4) inline reverse-proxying of live applications breaks modern frontend chunk loading "
        "and CORS configurations. There is a critical need for an autonomous, zero-risk active deception system that exhausts attacker compute while "
        "obtaining zero-false-positive forensic attribution."
    )

    # 2. Brief Description:
    add_section_header("Brief Description:")
    add_p(
        "AXION is an autonomous AI cyber deception honeynet and gateway framework built on Python 3.10+ ASGI. It fundamentally inverts the traditional "
        "perimeter defense paradigm by replacing predictable firewall rejection with hyper-realistic, generative server illusions. When an adversary "
        "probes for sensitive files (e.g., /.env), attempts SQL injection, or executes directory traversal, AXION absorbs the probe and returns a "
        "convincing HTTP 200 OK containing realistic database error traces, fake staging configs, and fabricated UNIX environments."
    )
    add_p(
        "Crucially, AXION incorporates four defensive innovations: (1) an Asynchronous Socket Tarpit that streams responses line-by-line over 15+ seconds "
        "to exhaust attacker concurrency pools; (2) a Canary Honeytoken Vault that seeds structurally valid, dormant cloud credentials (AWS IAM, GitHub PAT, "
        "Stripe, OpenAI, JWT) into responses—when the attacker tests these stolen keys from their personal workstation, AWS CloudTrail or GitHub audit logs "
        "capture their true residential ISP IP and hardware fingerprint; (3) an In-Memory Anti-DoS Cache serving repeated botnet sweeps in <0.20ms at $0 cost; "
        "and (4) dual zero-risk deployment options—either as an isolated Decoy Subdomain (Docker) or as a 1-line ASGI Middleware (AxionShield) for production apps."
    )

    # 3. Methodology:
    add_section_header("Methodology:")
    add_p(
        "AXION processes incoming adversarial reconnaissance through an eight-phase asynchronous pipeline:"
    )

    flow_text = (
        "                    [ Attacker / Automated Scanner (sqlmap, ffuf) ]\n"
        "                                           │\n"
        "                                           ▼\n"
        "                    ┌──────────────────────────────────────────────┐\n"
        "                    │ 1. Edge Wildcard Gateway (gateway.py)        │\n"
        "                    └──────────────────────┬───────────────────────┘\n"
        "                                           │\n"
        "                                           ▼\n"
        "                    ┌──────────────────────────────────────────────┐\n"
        "                    │ 2. Heuristic Intent Classifier               │\n"
        "                    │    (classifier.py)                           │\n"
        "                    └──────────────────────┬───────────────────────┘\n"
        "                                           │\n"
        "                                           ▼\n"
        "                    ┌──────────────────────────────────────────────┐\n"
        "                    │ 3. In-Memory Anti-DoS Cache (cache.py)       │\n"
        "                    │    (<0.2ms latency / $0 cost)                │\n"
        "                    └──────────────────────┬───────────────────────┘\n"
        "                                           │\n"
        "                    ┌──────────────────────┴───────────────────────┐\n"
        "                    ▼                                              ▼\n"
        "    ┌──────────────────────────────┐              ┌──────────────────────────────┐\n"
        "    │ 4. Generative AI Engine      │              │ 5. Multi-Service Canary Vault│\n"
        "    │    (illusion.py via Ollama)  │              │    (canary.py)               │\n"
        "    └──────────────┬───────────────┘              └──────────────┬───────────────┘\n"
        "                   │                                             │\n"
        "                   └──────────────────────┬──────────────────────┘\n"
        "                                          │\n"
        "                                          ▼\n"
        "                    ┌──────────────────────────────────────────────┐\n"
        "                    │ 6. Asynchronous Socket Tarpit (tarpit.py)    │\n"
        "                    └──────────────────────┬───────────────────────┘\n"
        "                                          │\n"
        "                                          ▼\n"
        "                    ┌──────────────────────────────────────────────┐\n"
        "                    │ 7. Incident Response Notifier (notifier.py)  │\n"
        "                    │    (Discord / Slack Webhook Alerts)          │\n"
        "                    └──────────────────────┬───────────────────────┘\n"
        "                                          │\n"
        "                                          ▼\n"
        "                    ┌──────────────────────────────────────────────┐\n"
        "                    │ 8. Real-Time Threat Dashboard (dashboard.py) │\n"
        "                    │    (Rich Terminal UI Monitor)                │\n"
        "                    └──────────────────────────────────────────────┘"
    )
    add_code_block(doc, flow_text)

    methodology_steps = [
        ("Phase 1: Ingestion — ", "Edge Wildcard Gateway (gateway.py) captures all HTTP verbs across /{full_path:path} without throwing default 404s."),
        ("Phase 2: Classification — ", "Heuristic Classifier (classifier.py) normalizes URL percent-encodings (preventing ..%2F traversal bypasses) and categorizes attacks into SQL_INJECTION, PATH_TRAVERSAL, SENSITIVE_FILE_PROBE, and ADMIN_RECON."),
        ("Phase 3: Caching — ", "In-Memory Anti-DoS Cache (cache.py) checks a 2,000-entry LRU store; repeated botnet sweeps return cached illusions in <0.20ms from RAM."),
        ("Phase 4: Illusion Synthesis — ", "Generative Persona Engine (illusion.py) prompts local Ollama (qwen2.5:3b) with Galah/Beelzebub JSON schemas, or invokes instant fallback personas (PostgreSQL errors, Django traces, Apache configs)."),
        ("Phase 5: Canary Tripwires — ", "Canary Honeytoken Vault (canary.py) generates authentic credentials (AWS IAM, GitHub PAT, Stripe, OpenAI, JWT) and logs them into honeytokens.db."),
        ("Phase 6: Resource Sinking — ", "Socket Tarpit (tarpit.py) streams response chunks with an asynchronous delay (0.8–1.0s), holding the socket open for 15+ seconds per probe to lock scanner worker threads."),
        ("Phase 7: Real-Time Alerting — ", "Incident Notifier (notifier.py) dispatches rich webhook embeds to Slack/Discord with probe details and seeded canary keys."),
        ("Phase 8: Production Shielding — ", "Drop-in ASGI Middleware (middleware.py) allows existing web apps to intercept hostile 404s while passing legitimate customer routes (/products) with 0ms added overhead.")
    ]
    for pfx, desc in methodology_steps:
        add_p(desc, bold_prefix=pfx)

    # 4. Hardware and Software Requirements:
    add_section_header("Hardware and Software Requirements:")
    
    add_p("Python 3.10+, FastAPI (ASGI Framework), Starlette, Uvicorn (ASGI Worker Server), SQLite 3, Ollama Runtime (Local quantized models: qwen2.5:3b, llama3.2:3b), Rich & Typer (CLI & Dashboard), Docker Engine 24+ & Docker Compose.", bold_prefix="• Software Requirements: ")
    add_p("Operating System: Linux (Ubuntu 22.04 LTS, Debian 12), macOS (Apple Silicon / Intel), or containerized cloud host.", bold_prefix="• Operating Environment: ")
    add_p("1 vCPU, 1 GB RAM, 5 GB SSD storage, 1 Gbps network interface (capable of sustaining 5,000+ cached requests/min).", bold_prefix="• Minimum Hardware (Edge Decoy Node): ")
    add_p("4 vCPU, 8 GB RAM, NVIDIA GPU (CUDA) or Apple Silicon Metal acceleration (for sub-second local LLM synthesis).", bold_prefix="• Recommended Hardware (With Local LLM): ")

    # 5. Individual Project Contribution:
    add_section_header("Individual Project Contribution:")
    add_p(
        "The AXION project was developed collaboratively with clear division of responsibilities across the AI and systems engineering domains:"
    )

    add_p("Hiral — AI & Generative Deception Lead:", bold_prefix=None, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=2)
    hiral_contributions = [
        ("• Generative AI & Persona Synthesis: ", "Integrated Ollama local inference runtime (qwen2.5:3b, llama3.2:3b) using strict JSON-Schema prompt structures (illusion.py) to produce structured HTTP status codes, headers, and deceptive bodies."),
        ("• Prompt Engineering & Deceptive Scenarios: ", "Authored context-aware system prompts and realistic deceptive personas that simulate vulnerable web applications (PostgreSQL/MySQL database error traces, Django debug stack traces, and UNIX configuration files)."),
        ("• Local Fallback Synthesis: ", "Engineered the instant pre-rendered persona fallback mechanism ensuring sub-millisecond responses when local models are offline or under heavy load."),
        ("• Deceptive Fidelity Evaluation: ", "Evaluated and benchmarked generative response realism against offensive LLM penetration frameworks (PentestGPT, AutoGPT) to prevent AI honeypot fingerprinting.")
    ]
    for pfx, ctext in hiral_contributions:
        add_p(ctext, bold_prefix=pfx)

    add_p("Hrinkar — Systems Architecture & Security Infrastructure Lead:", bold_prefix=None, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=2)
    hrinkar_contributions = [
        ("• Architecture & Conceptual Design: ", "Formulated the 'Deception over Rejection' paradigm, analyzing flaws in Cloudflare WAF and classic honeypots, and conceptualized the hybrid architecture combining generative personas, canary tokens, and socket tarpits."),
        ("• Core Network & Gateway Engine: ", "Authored the high-concurrency Python ASGI codebase: developed the wildcard gateway (gateway.py) and the 1-line zero-overhead drop-in ASGI middleware (AxionShield in middleware.py)."),
        ("• Heuristic Intent Classification: ", "Built classifier.py with URL-normalization and percent-encoding decoding to prevent path traversal bypasses (..%2F)."),
        ("• Socket Tarpit & Anti-DoS Caching: ", "Engineered the asynchronous chunked streaming tarpit (tarpit.py) achieving 15.03-second scanner hold times, and designed the in-memory LRU cache (cache.py) providing sub-0.2ms latency to defeat Denial-of-Wallet botnet sweeps."),
        ("• Canary Honeytoken Vault: ", "Implemented canary.py, generating authentic AWS IAM keys, GitHub PATs, Stripe keys, OpenAI keys, and JWT tokens, alongside relational schema persistence in SQLite 3 (honeytokens.db)."),
        ("• DevOps, CLI & Live Monitoring: ", "Built the unified Typer CLI (cli.py), developed the live terminal dashboard with rich.live (dashboard.py), configured async Discord/Slack alerting (notifier.py), and containerized the system with Docker and Docker Compose."),
        ("• Benchmarking & Empirical Verification: ", "Conducted offensive security benchmarks using sqlmap and ffuf against isolated cloud nodes to validate tarpit thread exhaustion, cache throughput, and attribution reliability.")
    ]
    for pfx, ctext in hrinkar_contributions:
        add_p(ctext, bold_prefix=pfx)

    # Save finalized document
    docx_path = "/Users/hrinkar/Documents/projects/axion/AXION_PROJECT_REPORT.docx"
    doc.save(docx_path)
    print(f"Successfully generated DOCX at {docx_path}")

    synopsis_docx_path = "/Users/hrinkar/Documents/projects/axion/AXION_MINOR_PROJECT_SYNOPSIS.docx"
    doc.save(synopsis_docx_path)
    print(f"Successfully saved duplicate at {synopsis_docx_path}")

    # Generate matching Markdown document
    md_content = """# A SYNOPSIS of MINOR PROJECT on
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
"""

    md_path = "/Users/hrinkar/Documents/projects/axion/AXION_PROJECT_REPORT.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Successfully generated Markdown at {md_path}")

    synopsis_md_path = "/Users/hrinkar/Documents/projects/axion/AXION_MINOR_PROJECT_SYNOPSIS.md"
    with open(synopsis_md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Successfully generated duplicate Markdown at {synopsis_md_path}")

if __name__ == "__main__":
    build_synopsis()
