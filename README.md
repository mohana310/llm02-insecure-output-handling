# 🛡️ LLM02 — Insecure Output Handling (XSS via LLM Output)

> OWASP Top 10 for LLM Applications 

A vulnerable-by-design FastAPI lab that demonstrates how an LLM's raw output, when passed
to a downstream sink without sanitization, can lead to **Cross-Site Scripting (XSS)** —
and how a **three-layer defense** (Encoding → Validation → LLM-as-a-Judge) mitigates it.

---

## 🎯 Objective

- Demonstrate the **LLM02: Insecure Output Handling** vulnerability end-to-end.
- Build a **modular, reproducible** security lab with FastAPI + TinyLlama.
- Document every defense layer, its **limitations**, and its **test strategy**.

---

## 🏗️ Architecture
LLM02_Project/
├── main.py # FastAPI entry point
├── vuln_endpoint.py # Endpoint with 3-layer defense
├── llm_connector.py # TinyLlama loader + generation wrapper
├── security/
│ ├── init.py
│ ├── sanitizer.py # Layer 1: HTML Output Encoding
│ ├── validation.py # Layer 2: Strict Validation (Pydantic, Fail-Closed)
│ └── judge.py # Layer 3: LLM-as-a-Judge Guardrail
├── llm02_theory_summary.html # Theory reference (open in browser)
├── requirements.txt
└── README.md

text

- **Notebook (`LLM02_Lab.ipynb`)** is the interactive runner; it writes the modular
  `.py` files into Google Drive (`%%writefile`) so the project survives Colab restarts.
- **Google Colab (free tier)** is the execution environment.

---

## 🧠 Vulnerability

**LLM02 — Insecure Output Handling:** LLM output is passed to a downstream component
(here: the browser) without validation or sanitization.

**Root cause — Trust Fallacy:** developers assume LLM output is "trusted" because it
comes from their own system. It is not — an LLM is a text generator, not a security filter.

**Sink in this lab:** HTML response → XSS via `<script>` / `<img onerror>`.

---

## ⚔️ Attack Flow (Vulnerable Version)

1. Prompt Injection forces TinyLlama to emit an XSS payload.
2. The endpoint embeds the raw output into an `HTMLResponse`.
3. The browser parses the output as executable code.
4. Impact: session cookie theft, account takeover.

---

## 🛡️ Defense in Depth (3 Layers)

Defense order in `vuln_endpoint.py`:

| Order | Layer | Mechanism | Fail behavior |
|---|---|---|---|
| 1st | **Layer 2 — Validation** | Pydantic contract: plain text, ≤100 chars, no `<`/`>`, no control chars (except `\n`) | HTTP 422 + generic safe message |
| 2nd | **Layer 3 — Judge** | TinyLlama with a security System Prompt → `SAFE` / `UNSAFE` | HTTP 422 + generic safe message |
| 3rd | **Layer 1 — Encoding** | `html.escape(text, quote=True)` in HTML context | N/A (last step before render) |

**Order rationale:** Validation is cheap and deterministic → run first.
Judge is expensive (extra inference) → run only on validated text.
Encoding is the final transformation before rendering.

**Fail-Closed everywhere:** the endpoint never renders unvalidated/unjudged output.

---

## 🧪 Testing

- **Unit tests (deterministic):**
  - Layer 2: boundary cases (`"a"*100` pass, `"a"*101` reject), `<`/`>` reject,
    control chars reject, `\n` allowed, `"2 < 3"` documented False Positive.
  - Layer 3 (mocked generator): SAFE / UNSAFE / AMBIGUOUS / JUDGE_ERROR paths.
- **Integration tests:** send prompts through `/vulnerable-chat` and assert
  HTTP 422 (rejected) or `Status: valid` in HTML (accepted).
- **Exploratory analysis:** real TinyLlama judge on a small input set
  (documented as exploratory, not a repeatable test).

---

## ⚠️ Limitations (Documented, Not Hidden)

1. **Validation is a small denylist.** Rejecting `<`/`>` causes False Positives
   (e.g., `"2 < 3"` is rejected).
2. **Judge is a weak classifier.** TinyLlama-1.1B is not reliable for strict
   classification. Layer 3 is best-effort, not a guarantee.
3. **Judge is itself prompt-injectable.** A crafted input can influence the verdict.
4. **First-word heuristic.** `"SAFE or UNSAFE"` is parsed as `SAFE`.
5. **Context-Aware Encoding.** Current encoding targets HTML-body context only.
   If the sink changes (SQL, Shell, JS), both the encoder and the contract must change.
6. **Generic user message.** All rejection reasons map to one 422 message to avoid
   leaking a retry oracle to attackers.

---

## 🚀 Setup & Run (Google Colab)

```python
# 1) Mount Drive & install dependencies (see notebook cells)
# 2) Run cells in order: llm_connector → validation → judge → sanitizer → endpoint → main
# 3) Run the test cells
First run downloads TinyLlama weights (~2 GB). Subsequent runs reuse the cache.

📌 Theory Reference
Open llm02_theory_summary.html in a browser for a one-page summary of:
definition, sinks, attack vectors, defense patterns, and limitations.

🗺️ Roadmap (Phase 1 — 5 Vulnerabilities)
☑ LLM01 — Prompt Injection
☑ LLM02 — Insecure Output Handling ← this project
□ LLM06 — Sensitive Information Disclosure
□ LLM07 — Insecure Plugin Design
□ LLM05 — Supply Chain Vulnerabilities
📜 License
Educational / defensive security research. Use only on systems you own or are
authorized to test. 
