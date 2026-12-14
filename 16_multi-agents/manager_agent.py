# sync agent sdk flow:
"""
                OPENAI AGENTS SDK - EXECUTION FLOW
                ==================================

                         USER INPUT
                  "What products are available?"
                              |
                              v
                       Runner.run()
                    Starts agent execution
                              |
                              v
                      INPUT GUARDRAILS
                    Validate incoming request
                              |
                              v
                   CUSTOMER FACING AGENT
                    Instructions + Model + Tools
                              |
                              v
                       MODEL EXECUTION
                  (Can involve multiple model
                   responses and tool calls)
                              |
                              v
                      OUTPUT GUARDRAILS
                     Validate final output
                              |
                              v
                          RunResult
                 Final output + Execution history
                        + Metadata


    NOTE:
    -----
    - Model execution can involve multiple API requests.
    - Agents can call tools or hand off to other agents.
    - Input/output guardrails run when configured.
    - RunResult contains the final response and execution details.
    - Streaming execution uses Runner.run_streamed().
"""


# Streaming execution flow (ASCII)
"""
              OPENAI AGENTS SDK - STREAMING FLOW
              ==================================

                         USER INPUT
                             |
                             v
                  Runner.run_streamed()
                             |
                             v
                    RunResultStreaming
                             |
                             v
                     stream_events()
                             |
                +------------+-------------+
                |            |             |
                v            v             v
          RAW RESPONSE   RUN ITEM       AGENT UPDATED
             EVENT        STREAM EVENT      STREAM EVENT
                |            |             |
                v            v             v
          Model/API      Tool calls,     Agent changes,
          text deltas    tool outputs,   handoffs
          and events     messages
                |            |             |
                +------------+-------------+
                             |
                             v
                    STREAM COMPLETED
                             |
                             v
                    RunResultStreaming
                      FINAL PROPERTIES
                             |
          +------------------+------------------+
          |                  |                  |
          v                  v                  v
     final_output        new_items          last_agent
          |
          +------------------+------------------+
                             |
                             v
                      OTHER METADATA
                             |
          +------------------+------------------+
          |                  |                  |
          v                  v                  v
     raw_responses     context_wrapper       interruptions
                            |
                            v
                           usage
                            |
               +------------+------------+
               |            |            |
               v            v            v
            requests    input_tokens  output_tokens
                            |
                            v
                       total_tokens
"""









from openai import OpenAI
from agents import Agent, Runner
from dotenv import load_dotenv
load_dotenv()


sales_agent = Agent(
    name="Sales agent",
    model="gpt-6-luna",
    instructions="You are a sales agent. You help users with sales-related questions.", 
)


refund_agent = Agent(
    name="Refund agent",
    model="gpt-6-luna",
    instructions="You are a refund agent. You help users with refund-related questions.",
)


customer_facing_agent = Agent(
    name="Customer facing agent",
    model="gpt-6-luna",
    instructions="You are a customer facing agent. You help users with general customer service questions.",
    tools=[
        sales_agent.as_tool(
            tool_name="sales_agent",
            tool_description="This tool is used to handle sales-related questions.",
        ),
        refund_agent.as_tool(
            tool_name="refund_agent",
            tool_description="This tool is used to handle refund-related questions.",
        ),
    ],
)



async def main():
    # query = "Hello, I have a question about my recent purchase. Can you help me with a refund?"
    query = "Hello, I want to buy a new product, Can you tell me what are the available options and their prices?"
    result = await Runner.run(customer_facing_agent, query) # type: ignore
    # print(dir(result))


    print([
    name for name in dir(result)
    if not name.startswith("_")
    ])

    print(result.__dict__)


    from dataclasses import fields

    for field in fields(result):
        print(field.name)

    usage= result.context_wrapper.usage

    print("\n========== TOTAL USAGE ==========")
    print("API Requests:", usage.requests)
    print("Input Tokens:", usage.input_tokens)
    print("Output Tokens:", usage.output_tokens)
    print("Total Tokens:", usage.total_tokens)

    print("\n========== PER REQUEST ==========")

    for i, request in enumerate(usage.request_usage_entries, 1):
        print(f"\nRequest {i}")
        print("Input:", request.input_tokens)
        print("Output:", request.output_tokens)
        print("Total:", request.total_tokens)

    print("[Response]", result.last_agent)
    print('\n')
    print("[Response]", result.final_output)
    print('\n')
    print("[New Items]", result.new_items)
    print('\n')
    print("[Raw Responses]", result.raw_responses)
    print('\n')
    print("[Guardrail Result]", result.input_guardrail_results)
    print('\n')
    print("[Full Result]", result)

import asyncio
from agents import Agent, Runner


async def main_stream():
    # query = "Hello"
    query = "Hello, I have a question about my recent purchase. Can you help me with a refund?"
    # query = "why we writed fast api router two or many tile like @router.get(/v1/hello) and @router.get(/v2/hello) in fastapi"

    stream_result = Runner.run_streamed(
        customer_facing_agent,
        query
    )

    print([
        name for name in dir(stream_result)
        if not name.startswith("_")
    ])

    async for event in stream_result.stream_events():
        if event.type == "raw_response_event":
            if event.data.type == "response.output_text.delta":
                pass
                # print(event.data.delta, end="", flush=True)



if __name__ == "__main__":
    import asyncio

    asyncio.run(main_stream())
    # asyncio.run(main())