"""The capstone graph: recall -> plan -> [retrieve x N in parallel] -> collect -> analyse -> verify -> qa -> (revise loop)
-> draft -> human approval -> finalize.  Every Day 1-6 idea appears here."""
import hashlib, json
from typing import Literal
from langchain_core.messages import HumanMessage
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.store.base import BaseStore
from langgraph.types import Command, Send, interrupt
from common import get_chat_model
from . import agents, retrieval
from .render import render_report
from .state import State

MAX_REVISIONS = 2

def build_graph(checkpointer=None, store=None, search_fn=None, planner_model=None, analyst_model=None):
    search_fn = search_fn or retrieval.search
    planner = planner_model or get_chat_model(responder=agents.planner_policy)
    analyst = analyst_model or get_chat_model(responder=agents.analyst_policy)

    def emit(**kw): get_stream_writer()(kw)

    def recall(state: State, *, store: BaseStore) -> dict:                       # long-term memory (Day 3)
        items = store.search((state["user_id"], "history")) if store else []
        prior = [i.value["question"] for i in items]
        return {"prior": prior, "trail": [f"memory: {len(prior)} earlier topic(s) for this user"]}

    def plan(state: State) -> dict:                                              # planning agent (Day 4)
        emit(status="planning")
        raw = planner.invoke([HumanMessage(agents.planner_prompt(state["question"], state["prior"]))]).content
        try:
            p = agents.Plan.model_validate_json(raw); note = "planner: ok"
        except Exception:                                                        # structured-output validation (Day 6)
            p = agents.Plan(queries=agents.plan_queries(state["question"]), sources=list(retrieval.SOURCES)); note = "planner: invalid output -> default plan"
        return {"plan": p.model_dump(), "trail": [f"{note}: {len(p.queries)} query x {len(p.sources)} sources"]}

    # --8<-- [start:fanout]
    def fan_out(state: State) -> list[Send]:                                     # parallel retrieval via Send (Day 2)
        plan = state["plan"]
        return [Send("retrieve", {"source": s, "query": q})
                for s in plan["sources"] for q in plan["queries"]]
    # --8<-- [end:fanout]

    def retrieve(job: dict) -> dict:                                             # tool execution + error isolation (Day 2/4)
        emit(status=f"searching {job['source']}")
        try:
            items = search_fn(job["source"], job["query"])
            return {"raw_evidence": items, "trail": [f"retrieve {job['source']}: {len(items)} items"]}
        except Exception as e:
            return {"errors": [f"{job['source']}: {type(e).__name__}"], "trail": [f"retrieve {job['source']}: FAILED ({type(e).__name__})"]}

    def collect(state: State) -> dict:
        seen, out = set(), []
        for e in sorted(state["raw_evidence"], key=lambda e: (e["source"], e["url"])):
            if e["url"] in seen: continue
            seen.add(e["url"])
            e = {**e, "quote": agents.clean(e["quote"])}
            out.append({**e, "id": f"e{len(out) + 1}", "suspicious": agents.looks_like_injection(e["title"] + " " + e["quote"])})
        flagged = sum(e["suspicious"] for e in out)
        return {"evidence": out, "trail": [f"collect: {len(out)} unique evidence items, {flagged} flagged as suspicious"]}

    # --8<-- [start:route]
    def after_collect(state: State) -> Literal["analyse", "insufficient"]:
        return "analyse" if any(not e["suspicious"] for e in state["evidence"]) else "insufficient"
    # --8<-- [end:route]

    # --8<-- [start:insufficient]
    def insufficient(state: State) -> dict:                                      # honest failure beats a hallucinated report
        msg = f"# Research report: {state['question']}\n\nInsufficient evidence was retrieved. No analysis was produced.\nSource problems: {state['errors'] or 'none'}"
        return {"report": msg, "final": msg, "status": "insufficient_evidence", "trail": ["insufficient evidence -> stopped"]}
    # --8<-- [end:insufficient]

    def analyse(state: State) -> dict:
        emit(status="analysing")
        usable = [e for e in state["evidence"] if not e["suspicious"]]
        prompt = agents.analyst_prompt(state["question"], usable, state["revisions"], state["qa"])
        for attempt in range(2):                                                 # bounded repair loop (Day 6)
            try:
                claims = agents.Claims.model_validate_json(analyst.invoke([HumanMessage(prompt)]).content).model_dump()["claims"]
                break
            except Exception:
                prompt += "\nRETRY: your previous output was not valid JSON for the schema."
        else:
            claims = []
        return {"claims": claims, "revisions": state["revisions"] + 1, "trail": [f"analyst: {len(claims)} claims (revision {state['revisions']})"]}

    def verify(state: State) -> dict:
        v = agents.verify_claims(state["claims"], state["evidence"])
        return {"verified": v, "trail": [f"verifier: {sum(c['grounded'] for c in v)}/{len(v)} claims grounded"]}

    def qa(state: State) -> dict:
        verdict = agents.qa_check(state["verified"])
        return {"qa": verdict, "trail": [f"qa: {verdict}"]}

    # --8<-- [start:loop]
    def after_qa(state: State) -> Literal["analyse", "draft"]:                   # loop with termination (Day 2)
        want_revision = state["qa"].startswith("REVISE")
        return "analyse" if want_revision and state["revisions"] <= MAX_REVISIONS else "draft"
    # --8<-- [end:loop]

    def draft(state: State) -> dict:
        return {"report": render_report(state), "trail": ["draft: report rendered (evidence and analysis kept separate)"]}

    # --8<-- [start:approval]
    def approval(state: State) -> Command[Literal["finalize", "rejected"]]:      # human-in-the-loop (Day 3)
        decision = interrupt({"report_preview": state["report"][:1500],
                              "qa": state["qa"]})
        ok = decision if isinstance(decision, bool) else bool(decision.get("approved"))
        label = "approved" if ok else "rejected"
        return Command(update={"trail": [f"human: {label}"]},
                       goto="finalize" if ok else "rejected")
    # --8<-- [end:approval]

    def finalize(state: State, *, store: BaseStore) -> dict:
        if store:
            key = hashlib.sha1(state["question"].encode()).hexdigest()[:10]
            store.put((state["user_id"], "history"), key, {"question": state["question"], "evidence": len(state["evidence"])})
        return {"final": state["report"] + "\n\n_Approved by a human reviewer._", "status": "approved", "trail": ["finalize: saved to memory"]}

    def rejected(state: State) -> dict:
        return {"final": "Report rejected by the human reviewer; nothing was published.", "status": "rejected"}

    g = StateGraph(State)
    for fn in (recall, plan, retrieve, collect, insufficient, analyse, verify, qa, draft, approval, finalize, rejected):
        g.add_node(fn.__name__, fn)
    g.add_edge(START, "recall").add_edge("recall", "plan")
    g.add_conditional_edges("plan", fan_out, ["retrieve"])
    g.add_edge("retrieve", "collect").add_conditional_edges("collect", after_collect)
    g.add_edge("analyse", "verify").add_edge("verify", "qa").add_conditional_edges("qa", after_qa)
    g.add_edge("draft", "approval").add_edge("finalize", END).add_edge("rejected", END).add_edge("insufficient", END)
    return g.compile(checkpointer=checkpointer, store=store)
