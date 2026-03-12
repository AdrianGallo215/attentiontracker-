import os
from dotenv import load_dotenv

load_dotenv()

# Backend
BACKEND_URL = os.getenv("BACKEND_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

# Server
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", 5000))
