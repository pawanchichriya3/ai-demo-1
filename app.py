import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Read secrets
AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")

# Basic sanity check
if not AZURE_API_KEY or not AZURE_ENDPOINT:
    raise ValueError(
        "Error: Missing API credentials. Make sure your .env file is configured correctly."
    )

# Remove any trailing slash
AZURE_ENDPOINT = AZURE_ENDPOINT.rstrip("/")

# Initialize the client
client = OpenAI(
    api_key=AZURE_API_KEY,
    base_url=f"{AZURE_ENDPOINT}/openai/v1",
)

# Define the prompt
messages = [
    {
        "role": "system",
        "content": "You are a helpful assistant.",
    },
    {
        "role": "user",
        "content": "Explain the agentic ai in simple english",
    },
]

try:
    print("Sending request to Azure AI Foundry model...")

    response = client.chat.completions.create(
        model=DEPLOYMENT_NAME,   # This should be your deployment name
        messages=messages,
        temperature=0.7,
        max_completion_tokens=150,
    )

    print("\n--- Model Response ---")
    print(response.choices[0].message.content)

except Exception as e:
    print(f"\nAn error occurred:\n{e}")