import asyncio
from app.services.llm_service import llm_service
from app.core.config import settings

async def main():
    try:
        metadata = {"title": "The impact of COVID-19 on student experiences", "authors": "Esteban M. Aucejo, Jacob F. French"}
        citations = await llm_service.generate_citations(metadata)
        print("Citations returned:")
        print(citations)
        for fmt in ['ieee', 'apa', 'mla', 'chicago', 'bibtex']:
            print(f"{fmt} type: {type(citations.get(fmt))}")
    except Exception as e:
        print("Raw Exception encountered:", str(e))

if __name__ == "__main__":
    asyncio.run(main())
