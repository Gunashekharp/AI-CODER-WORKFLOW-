from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agent import app as agent_app

api = FastAPI()


class Request(BaseModel):
    prompt: str = Field(default="", max_length=20000)
    design: dict[str, Any] | list[Any] | None = None
    plan: dict[str, Any] | list[Any] | None = None


agent_app.set_up()


@api.get("/")
async def root():
    return {"status": "ok", "endpoints": {"generate": {"method": "POST", "path": "/generate"}}}


@api.post("/generate")
async def generate(req: Request):
    if not req.prompt and req.design is None and req.plan is None:
        raise HTTPException(status_code=400, detail="At least one of prompt, design, or plan is required.")

    result = None
    async for chunk in agent_app.stream_query(prompt=req.prompt, design=req.design, plan=req.plan):
        result = chunk

    if not result or "code" not in result:
        raise HTTPException(status_code=502, detail="Failed to generate code.")

    return {"code": result["code"]}


app = api
