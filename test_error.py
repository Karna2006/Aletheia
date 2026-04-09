import asyncio
from api.routes.research import run_research, ResearchRequest
import os
from dotenv import load_dotenv

load_dotenv()

async def test_api():
    req = ResearchRequest(query="Reinforcement Learning", min_year=2020, max_results=10, relevance_threshold=12)
    # mock token logic
    res = await run_research(req=req, user_id="00000000-0000-0000-0000-000000000000")
    print(res)

asyncio.run(test_api())
