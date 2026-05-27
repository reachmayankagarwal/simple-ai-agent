import anthropic
import os
import json
from dotenv import load_dotenv

load_dotenv()


# Step 3: Tool definition
class CalculatorTool:
    """Tool for performing accurate mathematical calculations."""

    def get_schema(self):
        return {
            "name": "calculator",
            "description": "Performs mathematical calculations. Use for any arithmetic.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Math expression to evaluate e.g. '157.09 * 493.89'"
                    }
                },
                "required": ["expression"]
            }
        }

    def execute(self, expression):
        try:
            result = eval(expression)
            return {"result": result}
        except Exception:
            return {"error": "Invalid mathematical expression"}


# Steps 1 & 2: LLM brain + memory
class Agent:
    """A simple AI agent with memory and tool use."""

    def __init__(self, tools=None):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-sonnet-4-6"
        self.system_message = (
            "You are a helpful assistant that breaks down "
            "problems into steps and solves them systematically."
        )
        self.messages = []  # Step 2: persistent memory
        self.tools = tools or []
        self.tool_map = {tool.get_schema()["name"]: tool for tool in self.tools}

    def _get_tool_schemas(self):
        return [tool.get_schema() for tool in self.tools]

    def chat(self, message):
        # Accept both a plain string and a pre-built list (tool results)
        self.messages.append({"role": "user", "content": message})

        kwargs = dict(
            model=self.model,
            max_tokens=1024,
            system=self.system_message,
            messages=self.messages,
        )
        if self.tools:
            kwargs["tools"] = self._get_tool_schemas()

        response = self.client.messages.create(**kwargs)
        self.messages.append({"role": "assistant", "content": response.content})
        return response


# Step 4: Agent loop
def run_agent(user_input, max_turns=10):
    calculator_tool = CalculatorTool()
    agent = Agent(tools=[calculator_tool])

    for i in range(1, max_turns + 1):
        print(f"\n🔄 Iteration {i}")
        print(f"📥 Input: {user_input}")

        response = agent.chat(user_input)

        # Print any text the model produced this turn
        for block in response.content:
            if block.type == "text":
                print(f"🤖 Agent: {block.text}")

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"🔧 Using tool: {block.name} | Input: {block.input}")
                    tool = agent.tool_map[block.name]
                    result = tool.execute(**block.input)
                    print(f"✅ Tool result: {result}")
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result),
                    })
            # Feed results back as the next user turn
            user_input = tool_results
        else:
            # stop_reason == "end_turn" — extract final text answer
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""

    return "Max turns reached"


if __name__ == "__main__":
    print("=== Test 1: General Question (No Tool Needed) ===")
    run_agent("I have 4 apples. How many do you have?")

    print("\n=== Test 2: Math (Tool Required) ===")
    run_agent("What is 157.09 * 493.89?")

    print("\n=== Test 3: Multi-Step Reasoning ===")
    run_agent(
        "My brother is 32 years younger than my mum. "
        "My mum is 30 years older than me. I am 20. How old is my brother?"
    )
