from langgraph.graph import StateGraph,START,END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command
from typing import TypedDict

class refund(TypedDict):
     student: str
     amount: int
     approved: bool
     result: str

def prepare_refund(state: refund):
    print(f"preparing refund of ₹{state['amount']}for{state['student']}...")
    return{"result":"waiting for human approval"}

def approval_gate(state:refund):
    decision = interrupt({
        "message": "approve this refund?",
        "sudent": state["student"],
        "amount": state["amount"],
    })
    return {"approved":decision}

def process_refund(state:refund):
    if state["approved"] is True:
        print("MOCK REFUND API CALLED")
        return{"result": "refund rejected"}

builder = StateGraph(refund)
builder.add_node("prepare", prepare_refund)
builder.add_node("approval", approval_gate)
builder.add_node("process", process_refund)
builder.add_edge(START, "prepare")
builder.add_edge("prepare", "approval") 
builder.add_edge("approval", "process")
builder.add_edge("process", END)

graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable":{"thread_id": "student-001"}}
request = {"student": "rahul", "amount":2000,"approved":False,"result":""}

result = graph.invoke(request, config=config)
print("paused:", result["__interrupt__"])

decision = input("Enter approve or reject:").strip().lower()
result =  graph.invoke(Command(resume=(decision == "approve")),config=config)
print(result)