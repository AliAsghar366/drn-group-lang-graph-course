"""Day 1 · Lab 2 — State schemas: TypedDict vs Pydantic.  Run: python 02_state_schemas.py"""
from pydantic import BaseModel, ValidationError
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph


# --8<-- [start:typed]
class TypedState(TypedDict):
    age: int


def next_year(state: TypedState) -> dict:
    return {"age": state["age"] + 1}
# --8<-- [end:typed]


# --8<-- [start:pydantic]
class ModelState(BaseModel):
    age: int          # validated: "42" becomes 42, "banana" is rejected
# --8<-- [end:pydantic]


def next_year_model(state: ModelState) -> dict:
    return {"age": state.age + 1}


def build(schema, fn):
    return StateGraph(schema).add_node("next_year", fn).add_edge(START, "next_year").add_edge("next_year", END).compile()


def main() -> None:
    typed, model = build(TypedState, next_year), build(ModelState, next_year_model)
    print("typed  + valid   :", typed.invoke({"age": 41}))
    try:
        typed.invoke({"age": "banana"})
    except TypeError as e:
        print("typed  + invalid : crashed INSIDE the node ->", type(e).__name__)
    print("model  + valid   :", model.invoke({"age": 41}))
    # --8<-- [start:reject]
    try:
        model.invoke({"age": "banana"})
    except ValidationError as e:
        print("model  + invalid : rejected BEFORE the node ->", e.errors()[0]["type"])
    # --8<-- [end:reject]


if __name__ == "__main__":
    main()
