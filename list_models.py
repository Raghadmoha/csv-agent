import os
from dotenv import load_dotenv
from google.generativeai import configure, models

# Load your .env
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Configure the client
configure(api_key=api_key)

# List models
available_models = models.list_models()
print("Available models:")
for m in available_models:
    print(m.name)  # use .name, not ["name"]
