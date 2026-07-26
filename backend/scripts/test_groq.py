import asyncio
from app.services.llm_service import llm_service
from app.core.config import settings

async def main():
    print(f"Groq API Key present: {bool(settings.GROQ_API_KEY)}")
    print(f"Model configured: {llm_service.llm.model_name}")
    try:
        print("Attempting to generate summary...")
        chain = llm_service.llm
        response = await chain.ainvoke("Say hello")
        print("Success:", response.content)
    except Exception as e:
        print("Raw Exception encountered:")
        print(type(e))
        print(str(e))

if __name__ == "__main__":
    asyncio.run(main())
