from src.agents.agents import build_search_agent, build_reader_agent,writer_chain,critic_chain


def get_agent_output(agent_result):

    messages = agent_result["messages"]

    # The final message is the agent's response
    return messages[-1].content

def research_pipeline(topic: str):

    # Shared pipeline state
    state = {
        "topic": topic,
        "search_results": None,
        "scraped_content": None,
        "research_report": None,
        "critique_feedback": None
    }

    # STEP 1: SEARCH AGENT
    print("\n[1] Starting Search Agent...")

    search_agent = build_search_agent()

    search_result = search_agent.invoke({
        "messages": [
            {"role": "user", "content": topic}
        ]
    })

    state["search_results"] = get_agent_output(search_result)


    # STEP 2: READER AGENT
    print("\n[2] Starting Reader Agent...")

    reader_agent = build_reader_agent()

    reader_result = reader_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    f"Extract relevant information from these search results:\n"
                    f"{state['search_results']}"
                )
            }
        ]
    })

    state["scraped_content"] = get_agent_output(reader_result)


    # STEP 3: WRITER CHAIN
    print("\n[3] Generating Research Report...")

    state["research_report"] = writer_chain.invoke({
        "topic": state["topic"],
        "research": state["scraped_content"]
    })


    # STEP 4: CRITIC CHAIN
    print("\n[4] Evaluating Research Report...")

    state["critique_feedback"] = critic_chain.invoke({
        "report": state["research_report"]
    })


    return state