"""Prompt module for generating an essay outline.

Provides the base string `PLAN_PROMPT` and a template `PLAN_PROMPT_TEMPLATE`
that includes a `{topic}` placeholder suitable for use with
`langchain.PromptTemplate`.
"""

import importlib
from typing import TYPE_CHECKING, Any, Optional

PLAN_PROMPT = (
    "You are an expert writer tasked with creating a high-level outline for an essay. "
    "Write this outline for the topic provided by the user. Present an essay plan along with any notes "
    "or relevant instructions for the sections."
)


PLAN_PROMPT_TEMPLATE = (
    "You are an expert writer tasked with creating a high-level outline for an essay.\n"
    "Write this outline for the user-provided topic: {topic}\n"
    "Present an essay plan along with any notes or relevant instructions for the sections."
)


if TYPE_CHECKING:
    # Allow type checkers (Pylance, mypy) to resolve the symbol without
    # performing a runtime import that may fail in environments where
    # `langchain` is not installed.
    from langchain import PromptTemplate  # type: ignore


# Runtime placeholder; loaded lazily to avoid static import errors.
PromptTemplate: Optional[Any] = None


def _load_prompttemplate_class() -> None:
    """Attempt to dynamically load `PromptTemplate` from `langchain`.

    Uses importlib so static analyzers won't report an unknown import symbol.
    """
    global PromptTemplate
    if PromptTemplate is not None:
        return
    try:
        mod = importlib.import_module("langchain")
        PromptTemplate = getattr(mod, "PromptTemplate", None)
    except Exception:
        PromptTemplate = None


def make_plan_prompt_template():
    """Return a `PromptTemplate` (LangChain) built from `PLAN_PROMPT_TEMPLATE`.

    Returns `None` if `langchain` is not installed.
    """
    _load_prompttemplate_class()
    if PromptTemplate is None:
        return None
    try:
        return PromptTemplate.from_template(PLAN_PROMPT_TEMPLATE)
    except Exception:
        return PromptTemplate(input_variables=["topic"], template=PLAN_PROMPT_TEMPLATE)


__all__ = ["PLAN_PROMPT", "PLAN_PROMPT_TEMPLATE", "make_plan_prompt_template"]
