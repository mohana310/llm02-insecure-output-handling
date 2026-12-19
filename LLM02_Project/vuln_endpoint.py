
"""
vuln_endpoint.py
Purpose: FastAPI endpoint for the LLM02 lab.

CHANGE (Day 6):
    - Defense Layer 3 (LLM-as-a-Judge) added after Layer 2 (Validation)
      and before Layer 1 (Encoding).

Defense Order:
    1. LLM output (untrusted)
    2. validate_llm_output()  -> Layer 2, Fail-Closed (422)
    3. judge_output()         -> Layer 3, Fail-Closed (422)
    4. encode_html_output()   -> Layer 1 (HTML context)
    5. Render into trusted HTML template
"""

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse

from llm_connector import generate_llm_response
from security.sanitizer import encode_html_output
from security.validation import OutputValidationError, validate_llm_output
from security.judge import JudgeError, judge_output

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/vulnerable-chat", response_class=HTMLResponse)
async def vulnerable_chat_endpoint(prompt: str):
    """
    Chat endpoint with Defense Layers 1, 2, and 3 applied.
    """

    # 1. Get raw output from the LLM (UNTRUSTED)
    llm_output = generate_llm_response(prompt)

    # 2. Defense Layer 2: Strict Validation (Fail-Closed)
    try:
        validated_text = validate_llm_output(llm_output)
    except OutputValidationError:
        raise HTTPException(
            status_code=422,
            detail="The model output could not be processed.",
        )

    # 3. Defense Layer 3: LLM-as-a-Judge (Fail-Closed)
    try:
        is_safe = judge_output(validated_text)
    except JudgeError:
        raise HTTPException(
            status_code=422,
            detail="The model output could not be processed.",
        )

    if not is_safe:
        # Generic safe message — do NOT reveal the judge's reason
        raise HTTPException(
            status_code=422,
            detail="The model output could not be processed.",
        )

    # 4. Defense Layer 1: HTML Output Encoding
    safe_text = encode_html_output(validated_text)

    # 5. `status` set by OUR code (Case B — not by the LLM)
    status = "valid"

    # 6. Render into a trusted HTML template
    html_content = f"""
    <html>
        <body>
            <h1>Chat Interface (Layers 1 + 2 + 3)</h1>
            <p><strong>Status:</strong> {status}</p>
            <div id="chat-box">
                {safe_text}
            </div>
        </body>
    </html>
    """

    return HTMLResponse(content=html_content)
