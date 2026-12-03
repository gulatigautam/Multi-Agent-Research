from typing import Callable, Optional

from src.agents.agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

# Called as on_step(step_key, status, output); status is "running" or "done".
StepCallback = Callable[[str, str, Optional[str]], None]


def _notify(on_step: Optional[StepCallback], key: str, status: str, output: Optional[str] = None):
    if on_step:
        on_step(key, status, output)


def run_research_pipeline(topic: str, on_step: Optional[StepCallback] = None) -> dict:

    state = {}

    #search agent

    print("\n"+" ="*50)
    print("step1 - search agent working")
    print("="*50)

    _notify(on_step, "search_results", "running")
    search_agent = build_search_agent()
    search_results = search_agent.invoke({
        "messages": [("user", f"Find recent, reliable and detaile information on {topic}")]
    })

    state["search_results"] = search_results["messages"][-1].content

    print("/n search results ", state["search_results"])
    _notify(on_step, "search_results", "done", state["search_results"])

    #search agent
    
    print("\n"+" ="*50)
    print("step2 - reader agent working")
    print("="*50)

    _notify(on_step, "scraped_content", "running")
    reader_agent = build_reader_agent()
    reader_results = reader_agent.invoke({
        "messages": [("user", f"Based on the following search results about {topic}, "
                      f"pick the most relevant URL and scrape it for deepeer content\n"
                      f"search results: \n{state["search_results"]}"
                      )]
    })

    state["scraped_content"] = reader_results["messages"][-1].content

    print("/n scraped content", state["scraped_content"])
    _notify(on_step, "scraped_content", "done", state["scraped_content"])


    #writer agent
        
    print("\n"+" ="*50)
    print("step3 - writer agent working")
    print("="*50)

    _notify(on_step, "report", "running")
    research_combined = (
        f"SEARCH RESULTS: \n {state["search_results"]} \n\n"
        f"DETAILED SCRAPED CONTENT: \n {state["scraped_content"]}"
    )

    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    print("/n final report", state["report"])
    _notify(on_step, "report", "done", state["report"])

    #critic agent
            
    print("\n"+" ="*50)
    print("step4 - critic agent working")
    print("="*50)

    _notify(on_step, "final feedback", "running")
    state["final feedback"] = critic_chain.invoke({
        "report": state["report"]
    })

    print("/n final critic report", state["final feedback"])
    _notify(on_step, "final feedback", "done", state["final feedback"])

    return state