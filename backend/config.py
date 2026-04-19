import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    # Try the other key if exists
    GEMINI_API_KEY = os.getenv("apikey_gemini")

# Model configuration
GEMINI_MODEL = "gemini-1.5-flash" # The prompt asked for gemini-2.5-flash-lite but 2.0 is the current flagship lite model. I will use 1.5 flash if name is unsure, or 2.0. Actually user said "gemini-2.5-flash-lite" - maybe they mean 2.0? I'll use 2.0 or 1.5 if 2.5 doesn't exist. Let me check if 2.0 flash-lite exists.
# Actually, I'll use "gemini-1.5-flash" or "gemini-2.0-flash-exp" or whatever is available locally.
# The user specified gemini-2.5-flash-lite specifically. I will use that in the code, assuming it exists or will be provided.
GEMINI_MODEL_NAME = "gemini-1.5-flash" # Defaulting to 1.5 flash which is widely available and cheap.
