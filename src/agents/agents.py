
import os

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.tools.tools import web_search, scrape_url


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in environment variables")


# ==========================================
# INITIALIZE GEMINI
# ==========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.7,
    max_output_tokens=1024,
    google_api_key=GOOGLE_API_KEY
)


# ==========================================
# SEARCH AGENT
# ==========================================

def build_search_agent():

    search_agent = create_agent(
        model=llm,
        tools=[web_search],

        system_prompt="""
        You are an expert web research agent.

        Your responsibility is to search the internet
        for reliable and relevant information.

        Instructions:
        1. Understand the research topic.
        2. Use the web_search tool to find relevant information.
        3. Prefer trustworthy and authoritative sources.
        4. Collect useful search snippets and URLs.
        5. Return the search results in a structured format.
        """
    )

    return search_agent


# ==========================================
# READER AGENT
# ==========================================

def build_reader_agent():

    reader_agent = create_agent(
        model=llm,
        tools=[scrape_url],

        system_prompt="""
        You are an expert web content extraction agent.

        Your responsibility is to extract useful information
        from URLs provided by the search agent.

        Instructions:
        1. Identify URLs from the search results.
        2. Use scrape_url to extract website content.
        3. Focus on information relevant to the research topic.
        4. Preserve important facts, statistics and dates.
        5. Preserve source URLs.
        6. Return a structured research summary.
        """
    )

    return reader_agent


# ==========================================
# WRITER CHAIN
# ==========================================

writer_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are an expert research writer.

        Generate clear, structured, factual
        and insightful research reports.
        """
    ),

    (
        "human",
        """
        Write a detailed research report on the topic below.

        Topic:
        {topic}

        Research Gathered:
        {research}

        Structure the report as:

        1. Introduction
        2. Key Findings (minimum 3 well-explained points)
        3. Conclusion
        4. Sources (list all URLs found in the research)

        Be detailed, factual and professional.

        Do not invent facts or sources.
        """
    )

])

writer_chain = writer_prompt | llm | StrOutputParser()


# ==========================================
# CRITIC CHAIN
# ==========================================

critic_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are a sharp and constructive research critic.

        Evaluate research reports strictly.
        Focus on accuracy, completeness, relevance
        and quality of supporting evidence.
        """
    ),

    (
        "human",
        """
        Review the research report below and evaluate it strictly.

        Report:
        {report}

        Respond in this exact format:

        Score: X/10

        Strengths:
        - ...
        - ...

        Areas to Improve:
        - ...
        - ...

        One line verdict:
        ...
        """
    )

])

critic_chain = critic_prompt | llm | StrOutputParser()


# ==========================================
# HELPER: EXTRACT AGENT RESPONSE
# ==========================================




# ==========================================
# RESEARCH PIPELINE
# ==========================================


