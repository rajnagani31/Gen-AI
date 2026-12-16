from agents import Agent, Runner, SQLiteSession
from dotenv import load_dotenv
load_dotenv()
from agents.tool import function_tool
from agents.decorators import tool
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
import json

file_path = "handoff_plan.txt"

# @tool
# def read_plan_from_file(file_path: str) -> str:
#     """
#     This function reads the content of a file and returns it as a string.
#     Args:
#         file_path (str): The path to the file to be read.
#     Returns:
#         str: The content of the file.
#     """
#     with open(file_path, 'r') as file:
#         return file.read()
    
# @tool
# def generate_refund_issue(user_query: str) -> None:
#     """
#     This function generates a user refund issue based on the user query.
#     Args:
#         user_query (str): The query from the user.
#     Returns:
#         None
#     """
#     # This function generates a user refund issue based on the user query.
#     # stor user query in refunded_issue.txt

#     with open("refunded_issue.txt", 'w') as file:
#         file.write(user_query)

@function_tool(docstring_style="google")
def read_plan_from_file(file_path: str) -> str:
    """
    This function reads the content of a file and returns it as a string.
    Args:
        file_path (str): The path to the file to be read.
    Returns:
        str: The content of the file.
    """
    with open(file_path, 'r') as file:
        return file.read()

@function_tool()
def generate_refund_issue(user_query: str) -> None:
    """
    This function generates a user refund issue based on the user query.
    Args:
        user_query (str): The query from the user.
    Returns:
        None
    """
    # This function generates a user refund issue based on the user query.
    # store user query in refunded_issue.txt

    with open("refunded_issue.txt", 'w') as file:
        file.write(user_query)

    

sales_agent = Agent(
    name="Sales agent", 
    model="gpt-6-luna",
    instructions="You are a sales agent. You help users with sales-related questions." \
    "if customer asked about plans list and pricing then use read_plan_from_file tool to read the plan and pricing from handoff_plan.txt file and provide the details to customer.",
    tools=[read_plan_from_file]
)


refund_agent = Agent(
    name="Refund agent",
    model="gpt-6-luna",
    instructions="You are a refund agent. You help users with refund-related questions.",
    tools=[generate_refund_issue]
)


reception_agent = Agent(
    name="Reception agent",
    instructions="""
    You are a customer support routing agent.

    Routing rules:

    1. Sales-related queries:
       Hand off to Sales Agent.

    2. Refund-related queries:
       Hand off to Refund Agent.

    IMPORTANT:
    - Select exactly ONE agent per handoff.
    - Never request multiple handoffs.
    - If the query contains both sales and refund requests,
      ask the customer which one they want to handle first.
    """,
    handoffs=[sales_agent, refund_agent]
)

session = SQLiteSession(
    session_id="raj_conversation",
    db_path="conversation.db"
)




async def main():
    # user_query = "I want to know about your pricing plans."
    # user_query = "give me all plans i want to purchase a new plan after compelete this free trial."
    # user_query = "I bought a mini plan last week but I want to upgrade to a premium plan. Can you help me with the refund process for the mini plan and guide me on how to upgrade to the premium plan?"
    # user_query = "I want to refund my plan mini and process. id = abc123"
    user_query= 'what is my name?'
    # user_query = 'my name is raj'
    result = await Runner.run_sync(reception_agent, user_query, session=session)  # type: ignore
    # print(result.final_output)
    print(json.dumps(result.to_input_list(), indent=4, default=str))
    print("[Full Result]", result)

    print("History", 
    [
        name for name in dir(result)
        if not name.startswith("_")
    ])


import os

print("Current directory:", os.getcwd())
print("Database exists:", os.path.exists("conversation.db"))
print("Database path:", os.path.abspath("conversation.db"))

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())




