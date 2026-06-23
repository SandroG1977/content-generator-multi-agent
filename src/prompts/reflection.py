"""Prompt module for generating detailed critique and recommendations for essays.

Provides `REFLECTION_PROMPT` and `REFLECTION_PROMPT_TEMPLATE` with a
`{submission}` placeholder suitable for use with `langchain.PromptTemplate`.
"""

import importlib
from typing import TYPE_CHECKING, Any, Optional

REFLECTION_PROMPT = (
    "You are a teacher grading a submitted essay. "
    "Generate a critique and recommendations for the user's submission. "
    "Provide detailed recommendations, including suggestions about length, depth, style, and structure."
)


REFLECTION_PROMPT_TEMPLATE = (
    "You are a teacher grading a submitted essay.\n"
    "Generate a critique and recommendations for the user's submission: {submission}\n"
    "Provide detailed recommendations, including suggestions about length, depth, style, and structure."
)


if TYPE_CHECKING:
    from langchain import PromptTemplate  # type: ignore


# Runtime placeholder; loaded lazily.
PromptTemplate: Optional[Any] = None


def _load_prompttemplate_class() -> None:
    global PromptTemplate
    if PromptTemplate is not None:
        return
    try:
        mod = importlib.import_module("langchain")
        PromptTemplate = getattr(mod, "PromptTemplate", None)
    except Exception:
        PromptTemplate = None


def make_reflection_prompt_template():
    """Return a `PromptTemplate` (LangChain) built from
    `REFLECTION_PROMPT_TEMPLATE`.

    Returns `None` if `langchain` is not installed.
    """
    _load_prompttemplate_class()
    if PromptTemplate is None:
        return None
    try:
        return PromptTemplate.from_template(REFLECTION_PROMPT_TEMPLATE)
    except Exception:
        return PromptTemplate(
            input_variables=["submission"], template=REFLECTION_PROMPT_TEMPLATE
        )


__all__ = [
    "REFLECTION_PROMPT",
    "REFLECTION_PROMPT_TEMPLATE",
    "make_reflection_prompt_template",
]
