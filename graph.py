from langgraph.graph import StateGraph, END
from state import State

from nodes.cache import cache_check_node, cache_write_node
from nodes.guardrails import input_guardrail_node, output_guardrail_node
from nodes.graphrag import graphrag_node
from nodes.retrieval import retrieval_node
from nodes.reranker import reranker_node
from nodes.context_window import context_window_node
from nodes.generation import generation_node


# ─── Conditional Edge Functions ──────────────────────────────────

def should_skip_on_cache_hit(state: State) -> str:
    if state.get("cache_hit"):
        return "end"
    return "input_guardrails"


def should_skip_on_unsafe(state: State) -> str:
    if not state.get("is_safe", True):
        return "end"
    return "graphrag"


def should_skip_on_no_results(state: State) -> str:
    if not state.get("raw_documents"):
        return "end"
    return "retrieval"


# ─── Build Graph ─────────────────────────────────────────────────

def build_graph():
    graph = StateGraph(State)

    # add nodes
    graph.add_node("cache_check",      cache_check_node)
    graph.add_node("input_guardrails", input_guardrail_node)
    graph.add_node("graphrag",         graphrag_node)
    graph.add_node("retrieval",        retrieval_node)
    graph.add_node("reranker",         reranker_node)
    graph.add_node("context_window",   context_window_node)
    graph.add_node("generation",       generation_node)
    graph.add_node("output_guardrails",output_guardrail_node)
    graph.add_node("cache_write",      cache_write_node)

    # entry point
    graph.set_entry_point("cache_check")

    # cache hit → skip everything
    graph.add_conditional_edges(
        "cache_check",
        should_skip_on_cache_hit,
        {
            "end":              END,
            "input_guardrails": "input_guardrails"
        }
    )

    # unsafe query → skip everything
    graph.add_conditional_edges(
        "input_guardrails",
        should_skip_on_unsafe,
        {
            "end":     END,
            "graphrag": "graphrag"
        }
    )

    # no graph results → skip retrieval
    graph.add_conditional_edges(
        "graphrag",
        should_skip_on_no_results,
        {
            "end":       END,
            "retrieval": "retrieval"
        }
    )

    # linear from retrieval onwards
    graph.add_edge("retrieval",        "reranker")
    graph.add_edge("reranker",         "context_window")
    graph.add_edge("context_window",   "generation")
    graph.add_edge("generation",       "output_guardrails")
    graph.add_edge("output_guardrails","cache_write")
    graph.add_edge("cache_write",      END)

    return graph.compile()


rag_graph = build_graph()