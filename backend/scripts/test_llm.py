import asyncio
import google.generativeai as genai
from app.core.config import settings

def main():
    print(f"API Key present: {bool(settings.GEMINI_API_KEY)}")
    genai.configure(api_key=settings.GEMINI_API_KEY)
    try:
        models = genai.list_models()
        for m in models:
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
    except Exception as e:
        print("Raw Exception encountered:", str(e))

if __name__ == "__main__":
    main()
