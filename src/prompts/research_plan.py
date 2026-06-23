"""Prompt module for generating concise research queries to support essay writing.

Provides `RESEARCH_PLAN_PROMPT` and `RESEARCH_PLAN_PROMPT_TEMPLATE` with a
`{topic}` placeholder suitable for use with `langchain.PromptTemplate`.
"""

import importlib
from typing import TYPE_CHECKING, Any, Optional

RESEARCH_PLAN_PROMPT = (
    "You are a researcher tasked with providing information that can be used when writing the following essay. "
    "Generate a list of research queries that collect any relevant information. "
    "Generate at most 3 queries."
)


RESEARCH_PLAN_PROMPT_TEMPLATE = (
    "You are a researcher tasked with providing information that can be used when writing the following essay.\n"
    "Given the topic: {topic}\n"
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


def make_research_plan_prompt_template():
    """Return a `PromptTemplate` (LangChain) built from
    `RESEARCH_PLAN_PROMPT_TEMPLATE` or `None` if `langchain` is not installed.
    """
    _load_prompttemplate_class()
    if PromptTemplate is None:
        return None
    try:
        return PromptTemplate.from_template(RESEARCH_PLAN_PROMPT_TEMPLATE)
    except Exception:
        return PromptTemplate(
            input_variables=["topic"], template=RESEARCH_PLAN_PROMPT_TEMPLATE
        )


__all__ = [
    "RESEARCH_PLAN_PROMPT",
    "RESEARCH_PLAN_PROMPT_TEMPLATE",
    "make_research_plan_prompt_template",
]
