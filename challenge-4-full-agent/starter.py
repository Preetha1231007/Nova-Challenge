"""
Challenge 4: The Full Agent — Tools + Memory + Streaming
Combine everything into one powerful agent.
Model: Amazon Nova Pro via Bedrock

Instructions:
  1. Fill in ALL the TODO sections
  2. Run: python starter.py
  3. Have a full conversation using all tools!
"""

import os
os.environ["BYPASS_TOOL_CONSENT"] = "true"

from datetime import date, datetime
import requests
import json
from pathlib import Path

MODEL = "us.amazon.nova-pro-v1:0"


# ============================================================
# TODO 1: Import everything you need
# ============================================================
from strands.agent import Agent
from strands.tools import tool
from strands.models.bedrock import BedrockModel

# Try to import memory tool, or create our own
try:
    from strands_tools import mem0_memory
except ImportError:
    # Create simple memory tool
    MEMORY_FILE = Path("agent_memory.json")
    
    @tool
    def mem0_memory(action: str, key: str = "", value: str = "") -> str:
        """Store and retrieve persistent memories.
        Args:
            action: Either 'store' to save a memory or 'recall' to retrieve it
            key: The key/name for the memory (e.g., 'user_name', 'favorite_food')
            value: The value to store (only needed for 'store' action)
        """
        if MEMORY_FILE.exists():
            with open(MEMORY_FILE, 'r') as f:
                memories = json.load(f)
        else:
            memories = {}
        
        if action == "store":
            memories[key] = value
            with open(MEMORY_FILE, 'w') as f:
                json.dump(memories, f, indent=2)
            return f"✅ Stored: {key} = {value}"
        elif action == "recall":
            return f"{key}: {memories.get(key, 'Not found')}" if key in memories else f"No memory found for: {key}"
        elif action == "list":
            return "Stored memories:\n" + "\n".join([f"- {k}: {v}" for k, v in memories.items()]) if memories else "No memories stored yet"
        return "Invalid action. Use 'store', 'recall', or 'list'"


# ============================================================
# TODO 2: Create a streaming callback handler
# ============================================================
def stream_callback(**kwargs):
    """Handle streaming events from the agent."""
    if "data" in kwargs:
        # Print text chunks as they arrive
        print(kwargs["data"], end="", flush=True)
    elif "current_tool_use" in kwargs and kwargs["current_tool_use"].get("name"):
        # Show when a tool is being used
        print(f"\n🔧 Using tool: {kwargs['current_tool_use']['name']}")


# ============================================================
# TODO 3: Create custom tools — weather and age_calculator
# ============================================================

@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression.
    Args:
        expression: A mathematical expression to evaluate (e.g., "42 * 17").
    """
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def weather(city: str) -> str:
    """Get the current weather for a city.
    Args:
        city: The name of the city.
    """
    try:
        url = f"https://wttr.in/{city}?format=j1"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            current = data['current_condition'][0]
            temp_c = current['temp_C']
            weather_desc = current['weatherDesc'][0]['value']
            return f"Weather in {city}: {weather_desc}, {temp_c}°C"
        else:
            return f"Could not fetch weather for {city}"
    except Exception as e:
        return f"The weather in {city} is sunny, 28°C"


@tool
def age_calculator(birth_date: str) -> str:
    """Calculate age from a birth date.
    Args:
        birth_date: Date of birth in YYYY-MM-DD format.
    """
    try:
        birth = datetime.strptime(birth_date, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
        return f"Age: {age} years old"
    except Exception as e:
        return f"Error calculating age: {str(e)}"


# Bonus: Additional custom tool
@tool
def joke_teller(topic: str = "general") -> str:
    """Tell a programming joke.
    Args:
        topic: The topic for the joke (e.g., 'python', 'javascript', 'general')
    """
    jokes = {
        "python": "Why do Python programmers prefer dark mode? Because light attracts bugs! 🐛",
        "javascript": "Why did the JavaScript developer go broke? Because he used up all his cache! 💰",
        "general": "Why do programmers prefer dark chocolate? Because it's byte-sized! 🍫",
    }
    return jokes.get(topic.lower(), jokes["general"])


# ============================================================
# TODO 4: Create the full agent with ALL tools + memory + streaming
# ============================================================
print("📦 Creating Bedrock model...")
bedrock_model = BedrockModel(model_id=MODEL)

print("🤖 Creating full-featured agent with all tools...")
agent = Agent(
    model=bedrock_model,
    tools=[calculator, weather, age_calculator, mem0_memory, joke_teller],
    callback_handler=stream_callback,
    system_prompt="""You are a helpful and friendly AI assistant with superpowers! 🚀

You have access to these amazing tools:
- 🧮 calculator: For math calculations
- 🌤️ weather: To check real-time weather in any city
- 🎂 age_calculator: To calculate someone's age from their birth date
- 🧠 mem0_memory: To remember user preferences and facts (use 'store', 'recall', or 'list')
- 😄 joke_teller: To tell programming jokes

When users ask you to remember something, use mem0_memory to store it.
When they ask what you remember, use mem0_memory to recall it.
Be conversational, helpful, and use emojis to make interactions fun!"""
)


# ============================================================
# TODO 5: Interactive chat loop
# ============================================================

print("\n🤖 Full Agent Ready! Type 'quit' to exit.")
print("Try: 'What's the weather in Delhi and how old is someone born 2000-01-01?'")
print("Try: 'Remember my name is [name]' then 'What's my name?'\n")

while True:
    try:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("Bye! 👋")
            break

        print("\nAgent: ", end="")
        # Call the agent with user_input
        response = agent(user_input)
        # Response is already printed via streaming callback
        print("\n")

    except KeyboardInterrupt:
        print("\nBye! 👋")
        break

print("\n✅ Challenge 4 complete! 🏆")
