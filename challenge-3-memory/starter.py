"""
Challenge 3: Agent with Persistent Memory
Give your agent memory that survives restarts using FAISS.
Model: Amazon Nova Pro via Bedrock

Instructions:
  1. Fill in the TODO sections below
  2. Run: python starter.py
  3. Store some facts, then quit and restart to verify persistence
"""

import os
os.environ["BYPASS_TOOL_CONSENT"] = "true"

from strands.agent import Agent
from strands.models.bedrock import BedrockModel

MODEL = "us.amazon.nova-pro-v1:0"


# ============================================================
# TODO 1: Import mem0_memory from strands_tools
# ============================================================
# Try to import memory tool - it may be in strands_tools package
try:
    from strands_tools import mem0_memory
except ImportError:
    # If not available, we'll create a simple memory tool
    from strands.tools import tool
    import json
    from pathlib import Path
    
    # Simple file-based memory storage
    MEMORY_FILE = Path("agent_memory.json")
    
    @tool
    def mem0_memory(action: str, key: str = "", value: str = "") -> str:
        """Store and retrieve persistent memories.
        Args:
            action: Either 'store' to save a memory or 'recall' to retrieve it
            key: The key/name for the memory (e.g., 'user_name', 'favorite_food')
            value: The value to store (only needed for 'store' action)
        """
        # Load existing memories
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
            if key in memories:
                return f"{key}: {memories[key]}"
            else:
                return f"No memory found for: {key}"
        
        elif action == "list":
            if memories:
                return "Stored memories:\n" + "\n".join([f"- {k}: {v}" for k, v in memories.items()])
            else:
                return "No memories stored yet"
        
        return "Invalid action. Use 'store', 'recall', or 'list'"


# ============================================================
# TODO 2: Create an agent with mem0_memory tool
# ============================================================
print("📦 Creating Bedrock model...")
bedrock_model = BedrockModel(model_id=MODEL)

print("🤖 Creating agent with memory...")
agent = Agent(
    model=bedrock_model,
    tools=[mem0_memory],
    system_prompt="""You are a helpful assistant with persistent memory. 
    When users tell you to remember something, use the mem0_memory tool to store it.
    When users ask what you remember, use the mem0_memory tool to recall it.
    Be friendly and confirm when you've stored information."""
)


# ============================================================
# TODO 3: Interactive loop — chat with the memory agent
# ============================================================

print("\n🧠 Memory Agent Ready!")
print("Try: 'Remember that my name is [your name] and I love [food]'")
print("Then: 'What's my name and what food do I like?'")
print("Type 'quit' to exit.\n")

while True:
    try:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("Bye! 👋")
            break

        # Send user_input to the agent and print the response
        print("Agent: ", end="")
        response = agent(user_input)
        print(response)
        print()

    except KeyboardInterrupt:
        print("\nBye! 👋")
        break

print("\n✅ Challenge 3 complete!")
