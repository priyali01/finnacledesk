"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 8: Define agent state schema
class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: Annotated[list, operator.add]  # list of Content objects
    steps: Annotated[list, operator.add]  # list of step dicts
    ai_calls: int  # counter
    input_tokens: int  # cumulative
    output_tokens: int  # cumulative
    total_tokens: int  # cumulative
    tool_results: Annotated[list, operator.add]  # list of {"name": ..., "data": ...}
    reply: str  # final answer text


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Step 9: Create model_step node function (defined inside answer() to access session)
    async def model_step(state: AgentState) -> dict:
        """Call the AI model with available tools."""
        conversation = state["conversation"]
        
        # Get available tools from MCP server
        tools = await list_tools(session)
        
        # Call the model
        result = await call_model(conversation, tools)
        
        # Update counters and state
        ai_calls = state["ai_calls"] + 1
        usage = result["usage_metadata"]
        
        return {
            "conversation": [result["content"]],  # Append model's response
            "steps": [ai_step(ai_calls, result)],  # Append AI step
            "ai_calls": ai_calls,
            "input_tokens": state["input_tokens"] + usage["input_tokens"],
            "output_tokens": state["output_tokens"] + usage["output_tokens"],
            "total_tokens": state["total_tokens"] + usage["total_tokens"],
            "reply": result["text"] if result["text"] else state.get("reply", ""),
        }
    
    # Step 10: Create tool_step node function
    async def tool_step(state: AgentState) -> dict:
        """Execute all requested tools."""
        # Get the last message (model's response with tool calls)
        last_content = state["conversation"][-1]
        
        # Extract tool calls from the message
        tool_calls = [p.function_call for p in last_content.parts if hasattr(p, 'function_call') and p.function_call]
        
        # Execute each tool call
        calls_and_results = []
        steps_list = []
        results_list = []
        
        for call in tool_calls:
            start = time.time()
            try:
                # Call the tool through MCP with the asker's ID
                result = await call_tool(session, call.name, call.args or {}, asker_id)
                calls_and_results.append((call, result))
                seconds = time.time() - start
                
                # Create step for this tool call
                steps_list.append(make_tool_step(call.name, result, seconds))
                
                # Store tool result for citation tracking (only if not an exception)
                results_list.append({"name": call.name, "data": result})
            except Exception as e:
                # Tool failed - pass error to model
                calls_and_results.append((call, e))
                seconds = time.time() - start
                steps_list.append(make_tool_step(call.name, e, seconds))
        
        # Create the reply message for the model with tool results
        reply_content = tool_reply(calls_and_results)
        
        return {
            "conversation": [reply_content],  # Append tool results
            "steps": steps_list,  # Append tool steps
            "tool_results": results_list,  # Store for citation tracking
        }
    
    # Step 11: Create routing edge function
    def should_continue(state: AgentState) -> str:
        """Decide whether to continue to tools, or end."""
        # Check if we have a text reply - if so, we're done
        if state.get("reply"):
            return END
        
        # Check if we've hit the call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(
            hasattr(p, 'function_call') and p.function_call 
            for p in last_content.parts
        )
        
        if has_tool_calls:
            return "tool_step"
        else:
            return END
    
    # Step 12: Build and compile the graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("model_step", model_step)
    workflow.add_node("tool_step", tool_step)
    
    # Set entry point
    workflow.set_entry_point("model_step")
    
    # Add conditional edge from model
    workflow.add_conditional_edges(
        "model_step",
        should_continue,
        {
            "tool_step": "tool_step",
            END: END,
        }
    )
    
    # Add edge from tool back to model
    workflow.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = workflow.compile()
    
    # Step 13: Create initial state and invoke
    initial_content = types.Content(role="user", parts=[types.Part(text=text)])
    initial_state = {
        "conversation": [initial_content],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Step 14: Return final state as dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
