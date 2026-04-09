import asyncio
import logging
from graph.research_graph import build_graph

logging.basicConfig(level=logging.ERROR)

async def main():
    graph = build_graph()
    initial_state = {
        "query": "Test query",
        "config": {"max_results_per_source": 1, "min_year": 2024},
        "retry_count": 0
    }
    try:
        async for step in graph.astream(initial_state):
            print(f"Step completed: {list(step.keys())}")
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
