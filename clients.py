from clients import groq_client
import google.generativeai as genai
from config import GROQ_API_KEY, GEMINI_API_KEY
from groq import Groq


try:
    genai.configure(api_key=GEMINI_API_KEY)
    print("Gemini configured")
except Exception as e:
    print(f"Gemini configuration failed: {e}")


try:
    groq_client = Groq(api_key=GROQ_API_KEY)
    print("Groq client initialized")
except Exception as e:
    print(f"Groq client failed: {e}")
    groq_client = None

