
"""
security/sanitizer.py
Purpose: Output encoding utilities for LLM responses (Defense Layer 1).

Threat Model:
    - OWASP LLM02 (Insecure Output Handling)
    - Cross-Site Scripting (XSS) via raw HTML injection from LLM output

Limitation:
    - This module provides HTML-context encoding ONLY.
    - If the LLM output is routed to a different sink
      (JavaScript, SQL, Shell, CSS, URL, etc.), a DIFFERENT
      encoding strategy is required (see OWASP Context-Aware Encoding).
    - Encoding is NOT validation. A malformed-but-encoded payload can
      still cause harm downstream (see Day 5: strict validation layer).
"""

import html

def encode_html_output(text: str) -> str:
    """
    Encode untrusted text for safe embedding inside an HTML body context.

    Parameters:
        text (str): Raw, untrusted text (e.g., LLM output).

    Returns:
        str: HTML-encoded string that is safe to embed inside an HTML document.

    Defense Rationale:
        - html.escape() converts:
            &  ->  &amp;
            <  ->  &lt;
            >  ->  &gt;
            "  ->  &quot;
            '  ->  &#x27;
        - quote=True is REQUIRED to prevent attribute break-out
          when the text is later placed inside HTML attributes.
        - Result: the browser renders the payload as visible text,
          and does NOT execute it.
    """
    return html.escape(text, quote=True)
