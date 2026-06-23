from dotenv import load_dotenv
from tavily import TavilyClient
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated, List
from langgraph.checkpoint.sqlite import SqliteSaver
from prompts.writer import WRITER_PROMPT_TEMPLATE
from prompts.reflection import REFLECTION_PROMPT
from prompts.research_critique import RESEARCH_CRITIQUE_PROMPT

import pkgutil, langchain
import operator
import sqlite3
import sys
import os

import os

load_dotenv()

GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


conn = sqlite3.connect("checkpoints.db", check_same_thread=False)
memory = SqliteSaver(conn)


class AgentState(TypedDict):
    task: str
    plan: str
    draft: str
    critique: str
    content: str
    revision_number: int
    max_revisions: int


model = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0)


class Queries(BaseModel):
    queries: List[str]


print([m.name for m in pkgutil.iter_modules(langchain.__path__)])


# Add the repository root and src directory dynamically using __file__
_current_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.dirname(_current_dir)
sys.path.insert(0, _parent_dir)
sys.path.insert(0, _current_dir)

import src.prompts as agentPrompts
from langchain_core.messages import SystemMessage, HumanMessage
from prompts.plan import PLAN_PROMPT_TEMPLATE


def plan_node(state: AgentState):
    messages = [
        SystemMessage(content=PLAN_PROMPT_TEMPLATE.format(topic=state["task"])),
        HumanMessage(content=state["task"]),
    ]

    # use the chat model's generate method and extract the content
    result = model.invoke(messages)

    return {"plan": result.content}


from prompts.research_plan import RESEARCH_PLAN_PROMPT_TEMPLATE
from typing import cast

tavily = TavilyClient(api_key=TAVILY_API_KEY)


def research_plan_node(state: AgentState):
    # 1. Formatear el prompt con el topic y usar 'cast' para solucionar los errores de tipado (linter)
    queries_obj = cast(
        Queries,
        model.with_structured_output(Queries).invoke(
            [
                SystemMessage(
                    content=RESEARCH_PLAN_PROMPT_TEMPLATE.format(topic=state["task"])
                ),
                HumanMessage(content=state["task"]),
            ]
        ),
    )
    content = state["content"] or []

    # 2. Extraer de manera segura por si en runtime se devuelve un diccionario o un objeto Pydantic
    if isinstance(queries_obj, dict):
        queries_list = queries_obj.get("queries", [])
    elif hasattr(queries_obj, "queries"):
        queries_list = queries_obj.queries
    else:
        queries_list = []

    for q in queries_list:
        response = tavily.search(query=q, max_results=2)
        for r in response["results"]:
            content.append(r["content"])  # type: ignore
    return {"content": content}


def generation_node(state: AgentState):
    content = "\n\n".join(state["content"] or [])
    user_message = HumanMessage(
        content=f"{state['task']}\n\nHere is my plan:\n\n{state['plan']}"
    )
    messages = [
        SystemMessage(content=WRITER_PROMPT_TEMPLATE.format(content=content)),
        user_message,
    ]
    response = model.invoke(messages)
    return {
        "draft": response.content,
        "revision_number": state.get("revision_number", 1) + 1,
    }


def reflection_node(state: AgentState):
    messages = [
        SystemMessage(content=REFLECTION_PROMPT),
        HumanMessage(content=state["draft"]),
    ]
    response = model.invoke(messages)
    return {"critique": response.content}


from prompts.research_critique import RESEARCH_CRITIQUE_PROMPT_TEMPLATE

def research_critique_node(state: AgentState):
    # 1. Usar la plantilla con formato y type casting para evitar advertencias del linter
    queries_obj = cast(
        Queries,
        model.with_structured_output(Queries).invoke(
            [
                SystemMessage(
                    content=RESEARCH_CRITIQUE_PROMPT_TEMPLATE.format(
                        revision_details=state["critique"]
                    )
                ),
                HumanMessage(content=state["critique"]),
            ]
        )
    )
    content = state["content"] or []
    
    # 2. Extraer de manera segura por si en runtime se devuelve un diccionario o un objeto Pydantic
    if isinstance(queries_obj, dict):
        queries_list = queries_obj.get("queries", [])
    elif hasattr(queries_obj, "queries"):
        queries_list = queries_obj.queries
    else:
        queries_list = []
        
    for q in queries_list:
        response = tavily.search(query=q, max_results=2)
        for r in response["results"]:
            content.append(r["content"])  # type: ignore
    return {"content": content}


def should_continue(state):
    if state["revision_number"] > state["max_revisions"]:
        return END
    return "reflect"


builder = StateGraph(AgentState)
builder.add_node("planner", plan_node)
builder.add_node("generate", generation_node)
builder.add_node("reflect", reflection_node)
builder.add_node("research_plan", research_plan_node)
builder.add_node("research_critique", research_critique_node)
builder.set_entry_point("planner")

builder.add_conditional_edges(
    "generate", should_continue, {END: END, "reflect": "reflect"}
)

builder.add_edge("planner", "research_plan")
builder.add_edge("research_plan", "generate")
builder.add_edge("reflect", "research_critique")
builder.add_edge("research_critique", "generate")

graph = builder.compile(checkpointer=memory)

thread = {"configurable": {"thread_id": "1"}}
