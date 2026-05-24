"""
Challenge 1: Your First AI Agent
Build a simple agent using Strands SDK + LM Studio (runs locally!)

Instructions:
  1. Fill in the TODO sections below
  2. Run: python starter.py
  3. Make sure LM Studio server is running with a model loaded
"""

import os

# Set environment variables for LM Studio
os.environ["OPENAI_API_KEY"] = "lm-studio"  # Dummy key for LM Studio
os.environ["OPENAI_BASE_URL"] = "http://127.0.0.1:1234/v1"

# TODO 1: Import Agent from strands
from strands.agent import Agent

# TODO 2: Import OpenAIModel from strands (LM Studio uses OpenAI-compatible API)
from strands.models.openai import OpenAIModel

# TODO 3: Create an OpenAIModel instance pointing to LM Studio
# LM Studio runs on http://localhost:1234 by default
# The environment variables will configure the connection
lm_studio_model = OpenAIModel(
    model_id="google_gemma-4-e2b-it"  # Use your loaded model name
)

# TODO 4: Create an Agent with the lm_studio_model
# Using a helpful system prompt to guide the agent's behavior
agent = Agent(
    model=lm_studio_model,
    tools=[],
    system_prompt="You are a helpful assistant. Be brief and informative."
)

# TODO 5: Ask the agent a question and print the response
# Asking about Python programming
print("🤖 Agent: ", end="")
response = agent("Tell me a fun fact about Python programming")
print(response)

print("\n✅ Challenge 1 complete!")
