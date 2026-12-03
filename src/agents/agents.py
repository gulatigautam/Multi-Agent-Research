from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.tools.tools import web_search,scrape_url
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatAnthropic(model_name="claude-sonnet-4-6", 
                    api_key=os.getenv("ANTHROPIC_API_KEY"), 
                    temperature=0)

def build_search_agent():
    return create_agent(model=llm, 
                        tools=[web_search])

def build_reader_agent():
    return create_agent(model=llm, 
                        tools=[scrape_url])

# writer chain

writer_prompt = ChatPromptTemplate([
    ("system", "you are an expert research writer, write clear structured and insightful reports"),
    ("human", """write a detailed research report on the topic below.
    
    Topic: {topic}

    Research gathered:
    {research}

    Structure the report as:
    - Introduction
    - Key findings (mim 3 well explianed points)
    - Conclusion
    - Sources (list all URLs found in research)   
    
    Be detailed, factual and professional""")
])

writer_chain = writer_prompt | llm | StrOutputParser()

# critic chain

critic_prompt = ChatPromptTemplate([
    ("system", "you are a sharp and constructive research critic, be honest and specific"),
    ("human", """review the below research report and evaluate it strictly.
    
    Report: {report}

    Respond in this exact format:

    Score: x/10

    Strengths:
    - ...
    - ...

    Areas to improve:
    - ...
    - ...

    One line verdict:
    ...""")
])

critic_chain = critic_prompt | llm | StrOutputParser()