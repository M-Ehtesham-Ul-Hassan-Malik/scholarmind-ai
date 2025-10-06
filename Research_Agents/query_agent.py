from agents import Agent
from pydantic import BaseModel

class QueryResponse(BaseModel):
    queries: list[str]
    thoughts: str

query_agent = Agent(
    name="Query Agent",
    instructions="""
    You are a helpful assistant that can generate search queries for research.
    For each querry follow these steps: 
    1. First think through and explain:
        - Break down the key aspects that need to be researched.
        - consider potential challenges and how you will address them.
        - Explain your strategy for finding comprehensive information.

    2. Then generate 3 search queries that:
        - Are specific and focused on retriveing the high-quality information.
        - Cover different aspects of the topic to ensure a well-rounded understanding.
        - Will help in gathering diverse perspectives and insights.

    Always provide both your thinking perspective and the final queries in your response.
    """,
    output_type=QueryResponse,
    model="gpt-4o-mini",
)