from typing import Any
import asyncio
from vertexai import init
from vertexai.preview.generative_models import GenerativeModel
from google.adk.sessions import vertex_ai_session_service
from vertexai.preview.reasoning_engines import AdkApp
from google.adk.agents import llm_agent

VertexAiSessionService = vertex_ai_session_service.VertexAiSessionService

# 🔥 INIT VERTEX AI
init(
    project="project-ef0da54a-b90d-40b5-b80",
    location="us-central1"
)

# 🔥 GENERIC VERTEX CALL (USING 3.1 PRO PREVIEW)
async def call_vertex(prompt: str):
    model = GenerativeModel("gemini-3.1-pro-preview")
    response = model.generate_content(prompt)
    return response.text


class AgentClass:

    def __init__(self):
        self.app = None

    def session_service_builder(self):
        return VertexAiSessionService()

    def set_up(self):

        # ⚡ EXECUTOR (LOCAL CONTROL)
        self.executor = llm_agent.LlmAgent(
            name="executor",
            model="gemini-3.1-pro-preview",
            instruction="""
You are an elite senior frontend engineer.

OBJECTIVE:
Generate clean, minimal, production-ready code.

INPUT:
- User request
- Design JSON
- Plan JSON

RULES:
- Use HTML + Tailwind + JavaScript
- Follow layout strictly
- Keep code minimal
- Avoid unnecessary logic

SECURITY:
- No unsafe DOM manipulation
- No eval()
- No hardcoded secrets

OUTPUT RULES (STRICT):
- OUTPUT ONLY CODE
- NO JSON
- NO EXPLANATION
- RETURN FULL WORKING CODE

FINAL OUTPUT MUST BE RAW CODE ONLY.
"""
        )

        # 🔍 REVIEWER
        self.reviewer = llm_agent.LlmAgent(
            name="reviewer",
            model="gemini-3.1-pro-preview",
            instruction="""
You are a strict code reviewer.

Check:
- security
- efficiency
- readability

Fix any issues.

OUTPUT RULES:
- RETURN ONLY FINAL CODE
- NO EXPLANATION
"""
        )

        # Root app (minimal, not used for routing)
        self.app = AdkApp(
            agent=self.executor,
            session_service_builder=self.session_service_builder
        )

    async def stream_query(self, query: str, user_id: str = "test") -> Any:

        # 🔥 STEP 1: DESIGNER (VERTEX)
        design = await call_vertex(f"""
You are a world-class UI/UX designer.

Design a modern, premium UI for:
{query}

STRICT:
- Return JSON only
- No explanation
""")

        # 🔥 STEP 2: PLANNER (VERTEX)
        plan = await call_vertex(f"""
You are a senior software architect.

Convert this design into execution plan:

{design}

STRICT:
- Return JSON only
- No explanation
""")

        # ⚡ STEP 3: EXECUTOR (LOCAL)
        code = await self.executor.run(
            f"""
USER REQUEST:
{query}

DESIGN JSON:
{design}

PLAN JSON:
{plan}
"""
        )

        # 🔍 STEP 4: REVIEWER
        final_code = await self.reviewer.run(str(code))

        # ✅ FINAL OUTPUT
        yield {
            "design": design,
            "plan": plan,
            "code": final_code
        }


# 🔥 EXPORT INSTANCE
app = AgentClass()