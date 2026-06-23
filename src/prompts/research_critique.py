"""Prompt module for generating research queries to support requested revisions.

Provides `RESEARCH_CRITIQUE_PROMPT` and `RESEARCH_CRITIQUE_PROMPT_TEMPLATE` with a
`{revision_details}` placeholder suitable for use with `langchain.PromptTemplate`.
"""

import importlib
from typing import TYPE_CHECKING, Any, Optional

RESEARCH_CRITIQUE_PROMPT = (
    "You are a researcher tasked with providing information that can be used when making any requested revisions (as described below). "
    "Generate a list of research queries that collect any relevant information. "
    "Generate at most 3 queries."
)


RESEARCH_CRITIQUE_PROMPT_TEMPLATE = (
    "You are a researcher tasked with providing information that can be used when making any requested revisions (as described below).\n"
    "Revision details: {revision_details}\n"
    "Generate a list of research queries that collect any relevant information. Generate at most 3 concise queries."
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


def make_research_critique_prompt_template():
    """Return a `PromptTemplate` (LangChain) built from
    `RESEARCH_CRITIQUE_PROMPT_TEMPLATE` or `None` if `langchain` is not installed.
    """
    _load_prompttemplate_class()
    if PromptTemplate is None:
        return None
    try:
        return PromptTemplate.from_template(RESEARCH_CRITIQUE_PROMPT_TEMPLATE)
    except Exception:
        return PromptTemplate(
            input_variables=["revision_details"],
            template=RESEARCH_CRITIQUE_PROMPT_TEMPLATE,
        )


__all__ = [
    "RESEARCH_CRITIQUE_PROMPT",
    "RESEARCH_CRITIQUE_PROMPT_TEMPLATE",
    "make_research_critique_prompt_template",
]
