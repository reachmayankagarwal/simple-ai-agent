# Simple AI Agent

A minimal AI agent built in Python using the [Anthropic API](https://www.anthropic.com/) — no LangChain, no CrewAI, just the raw SDK. Implements the four foundational building blocks of any LLM-powered agent:

1. **Brain** — Claude as the LLM with a system prompt
2. **Memory** — persistent conversation history across turns
3. **Tools** — a `CalculatorTool` the model can call on demand
4. **Agent loop** — iterates until the model reaches a final answer

---

## Project Structure

```
Simple AI Agent/
├── agent.py          # Full agent implementation
├── requirements.txt  # Python dependencies
├── .env.example      # API key template
└── README.md
```

---

## Prerequisites

- Python 3.8 or higher
- An [Anthropic API key](https://console.anthropic.com/)

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/reachmayankagarwal/simple-ai-agent.git
cd simple-ai-agent
```

### 2. Create a virtual environment (recommended)

```bash
# macOS / Linux
python -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Copy the example env file and add your Anthropic API key:

```bash
cp .env.example .env
```

Open `.env` and replace `your_key_here` with your actual key:

```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxx
```

> Get your key at [console.anthropic.com](https://console.anthropic.com/) → API Keys.

---

## Running the Agent

```bash
python agent.py
```

The script runs three built-in tests:

| Test | What it exercises |
|------|-------------------|
| General question | Model answers directly — no tool needed |
| Arithmetic | Model calls `CalculatorTool` to compute `157.09 × 493.89` |
| Multi-step reasoning | Model chains logic + arithmetic across several turns |

### Example output

```
=== Test 2: Math (Tool Required) ===

🔄 Iteration 1
📥 Input: What is 157.09 * 493.89?
🤖 Agent: I'll calculate that for you.
🔧 Using tool: calculator | Input: {'expression': '157.09 * 493.89'}
✅ Tool result: {'result': 77592.3801}

🔄 Iteration 2
📥 Input: [tool result]
🤖 Agent: 157.09 × 493.89 = **77,592.38**
```

---

## How It Works

### Step 1 — The Brain (`Agent.__init__`)

```python
self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
self.model = "claude-sonnet-4-6"
self.system_message = "You are a helpful assistant that breaks down problems into steps..."
```

The model and system prompt define the agent's personality and reasoning style.

### Step 2 — Memory (`self.messages`)

```python
self.messages = []  # grows with every turn

self.messages.append({"role": "user",      "content": message})
self.messages.append({"role": "assistant", "content": response.content})
```

The entire conversation history is sent on every API call, giving the model full context across turns.

### Step 3 — Tools (`CalculatorTool`)

```python
class CalculatorTool:
    def get_schema(self):   # tells the model what the tool does and what inputs it takes
        ...
    def execute(self, expression):   # runs when the model decides to call it
        return {"result": eval(expression)}
```

Tools are registered by passing them to `Agent(tools=[...])`. The agent builds a `tool_map` keyed by name for fast dispatch.

### Step 4 — The Agent Loop (`run_agent`)

```
while turns < max_turns:
    response = agent.chat(input)
    
    if stop_reason == "tool_use":
        execute each tool call
        feed results back as the next user message
    else:                         # stop_reason == "end_turn"
        return the final text answer
```

The loop runs until the model sets `stop_reason = "end_turn"` (final answer) or `max_turns` is reached.

---

## Extending the Agent

### Add a new tool

```python
class WebSearchTool:
    def get_schema(self):
        return {
            "name": "web_search",
            "description": "Search the web for up-to-date information.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"]
            }
        }

    def execute(self, query):
        # implement your search logic here
        return {"results": [...]}
```

Then register it:

```python
agent = Agent(tools=[CalculatorTool(), WebSearchTool()])
```

### Change the model

Update `self.model` in `Agent.__init__`:

```python
self.model = "claude-opus-4-7"   # most capable
self.model = "claude-haiku-4-5"  # fastest / cheapest
```

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `anthropic` | Official Anthropic Python SDK |
| `python-dotenv` | Loads `.env` file into `os.environ` |

---

## License

MIT
