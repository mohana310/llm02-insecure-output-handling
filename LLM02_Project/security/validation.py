
"""
security/validation.py
Purpose: Defense Layer 2 — Strict validation of LLM output (Fail-Closed).

Contract (MVP):
    - Plain text only
    - max_length = 100 characters
    - No '<' or '>' characters
    - No control characters, EXCEPT '\n' (allowed for multi-line responses)

Behavior:
    - On violation: log the rule that was violated (NOT the raw payload),
      then raise OutputValidationError.
    - The caller (endpoint) must Fail-Closed (HTTP 422 + generic message).
"""

import logging
import unicodedata

from pydantic import BaseModel, Field, ValidationError, field_validator

logger = logging.getLogger(__name__)


class OutputValidationError(Exception):
    """Raised when the LLM output violates the MVP contract."""
    pass


class LLMOutputContract(BaseModel):
    """
    MVP contract for LLM output: plain text, bounded, HTML-free.
    """
    text: str = Field(
        ...,
        max_length=100,
        description="Plain-text LLM output. Max 100 characters."
    )

    @field_validator("text")
    @classmethod
    def reject_html_chars(cls, value: str) -> str:
        """Reject '<' and '>' — they are not valid in our plain-text contract."""
        if "<" in value or ">" in value:
            raise ValueError("HTML characters '<' and '>' are not allowed")
        return value

    @field_validator("text")
    @classmethod
    def reject_control_chars(cls, value: str) -> str:
        """Reject control characters, except '\n' (newline is allowed)."""
        for ch in value:
            if unicodedata.category(ch) == "Cc" and ch != "\n":
                raise ValueError("Control characters are not allowed")
        return value


def validate_llm_output(raw: str) -> str:
    """
    Validate the raw LLM output against the MVP contract.

    Args:
        raw (str): Raw LLM output (UNTRUSTED).

    Returns:
        str: The validated text (safe to pass to Layer 1 Encoding).

    Raises:
        OutputValidationError: If the output violates the contract.
    """
    try:
        model = LLMOutputContract(text=raw)
        return model.text
    except ValidationError as exc:
        # Log the reason(s) but NEVER the raw payload.
        reasons = "; ".join(
            f"{err['loc'][0]}: {err['msg']}" for err in exc.errors()
        )
        logger.warning(
            "LLM output rejected by contract | reasons=%s | raw_len=%d",
            reasons,
            len(raw),
        )
        raise OutputValidationError("LLM output violates contract") from exc
