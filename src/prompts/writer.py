"""Prompt module for producing 5-paragraph essays.

Provides the base string `WRITER_PROMPT` and a template
`WRITER_PROMPT_TEMPLATE` that includes a `{content}` placeholder suitable
for use with `langchain.PromptTemplate`.
"""

import importlib
from typing import TYPE_CHECKING, Any, Optional

WRITER_PROMPT = (
    "You are a writing assistant tasked with producing excellent 5-paragraph essays. "
    "Generate the best possible essay for the user's request and the initial outline. "
    "If the user provides critique, respond with a revised version of your previous attempts. "
    "Use all information below as needed:\n\n------------\n\n"
)


WRITER_PROMPT_TEMPLATE = (
    "You are a writing assistant tasked with producing excellent 5-paragraph essays.\n"
    "Generate the best possible essay for the user's request and the initial outline.\n"
    "If the user provides critique, respond with a revised version of your previous attempts.\n"
    "Use all information below as needed:\n\n------------\n\n{content}"
)


if TYPE_CHECKING:
    # Allow static type checkers to resolve the symbol without requiring
    # `langchain` to be installed at runtime.
    from langchain import PromptTemplate  # type: ignore


# Runtime placeholder; loaded lazily.
PromptTemplate: Optional[Any] = None


def _load_prompttemplate_class() -> None:
    """Attempt to dynamically load `PromptTemplate` from `langchain`."""
    global PromptTemplate
    if PromptTemplate is not None:
        return
    try:
        mod = importlib.import_module("langchain")
        PromptTemplate = getattr(mod, "PromptTemplate", None)
    except Exception:
        PromptTemplate = None


def make_writer_prompt_template():
    """Return a `PromptTemplate` (LangChain) built from
    `WRITER_PROMPT_TEMPLATE`.

    Returns `None` if `langchain` is not installed.
    """
    _load_prompttemplate_class()
    if PromptTemplate is None:
        return None
    try:
        return PromptTemplate.from_template(WRITER_PROMPT_TEMPLATE)
    except Exception:
        return PromptTemplate(
            input_variables=["content"], template=WRITER_PROMPT_TEMPLATE
        )


__all__ = ["WRITER_PROMPT", "WRITER_PROMPT_TEMPLATE", "make_writer_prompt_template"]
