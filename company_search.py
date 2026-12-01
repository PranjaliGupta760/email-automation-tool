import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def search_company(company_name):
    query = f"{company_name} what they do"
    response = client.search(query=query, max_results=2)
    results = response.get("results", [])
    if not results:
        return None
    snippets = [r.get("content", "") for r in results]
    return " ".join(snippets)

if __name__ == '__main__':
    test_company = "Example Company"
    result = search_company(test_company)
    print(f"Search result for '{test_company}':\n")
    print(result)