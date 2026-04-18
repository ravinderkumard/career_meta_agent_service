from fastapi import FastAPI
from pydantic import BaseModel
from agent.career_meta_agent import CareerMetaAgent

app = FastAPI()
career_agent = CareerMetaAgent()

class QueryRequest(BaseModel):
    query: str
    mode: str = "interactive"   # interactive | weekly
    context: dict = {}

@app.post("/query")
def query(req: QueryRequest):
    return career_agent.handle_request(req.query)

@app.post("/weekly-run")
def weekly_run():
    return career_agent.run_weekly_cycle()

@app.get("/health")
def health():
    return {"status": "ok"}