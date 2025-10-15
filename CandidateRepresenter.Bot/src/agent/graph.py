"""LangGraph agent graph definition."""

from typing import Literal

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from lmnr import Laminar

from .state import AgentState
from .prompts import build_system_prompt
from ..tools.question_examples_tool import get_question_examples
from ..tools.application_context_tool import get_application_context
from ..config import settings


# Initialize Laminar if API key is present
if settings.lmnr_api_key:
    Laminar.initialize(project_api_key=settings.lmnr_api_key)


async def initialize_context(state: AgentState) -> AgentState:
    """Initialize the agent context by loading Q&A examples and building system prompt.

    This node runs once at the beginning to load all necessary context.

    Args:
        state: Current agent state

    Returns:
        Updated state with system prompt and examples_loaded flag
    """
    # Only load examples if not already loaded
    if state.get("examples_loaded", False):
        return state

    # Fetch current job application context
    app_context = await get_application_context(state["job_application_id"])

    # Fetch Q&A examples and user profile
    examples_yaml = await get_question_examples(state["job_application_id"])

    # Extract user profile from the YAML
    # The YAML formatter includes user_profile section with all necessary fields
    import yaml

    data = yaml.safe_load(examples_yaml)
    user_profile = data.get("user_profile", {})

    # Build system prompt with current job context and embedded examples
    system_prompt = build_system_prompt(
        career_ambitions=user_profile.get("career_ambitions", ""),
        values=user_profile.get("values", ""),
        skills_and_strengths=user_profile.get("skills_and_strengths", ""),
        industries_and_roles=user_profile.get("industries_and_roles", ""),
        question_examples_yaml=examples_yaml,
        job_title=app_context.job_title,
        job_description=app_context.job_description,
        job_requirements=app_context.job_requirements,
        company_name=app_context.company_name,
        company_description=app_context.company_description,
        company_website=app_context.company_website,
    )

    return {
        **state,
        "system_prompt": system_prompt,
        "examples_loaded": True,
    }


async def call_model(state: AgentState) -> AgentState:
    """Call the LLM with the system prompt and conversation history.

    Args:
        state: Current agent state with messages and system prompt

    Returns:
        Updated state with LLM response added to messages
    """
    # Get the LLM
    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0.7,
    )

    # Prepare messages with system prompt
    messages = [SystemMessage(content=state["system_prompt"])] + state["messages"]

    # Invoke the model
    response = await llm.ainvoke(messages)

    # Return updated state with response
    return {
        **state,
        "messages": state["messages"] + [response],
    }


def create_agent_graph() -> StateGraph:
    """Create the LangGraph agent graph.

    Returns:
        Compiled StateGraph ready for invocation
    """
    # Create the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("initialize", initialize_context)
    workflow.add_node("agent", call_model)

    # Define the flow
    workflow.set_entry_point("initialize")
    workflow.add_edge("initialize", "agent")
    workflow.add_edge("agent", END)

    # Compile the graph
    return workflow.compile()
