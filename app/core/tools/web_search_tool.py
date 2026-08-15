from tavily import TavilyClient

from app.config.settings import TAVILY_API_KEY


class WebSearchTool:
    """Busca informações atuais na web usando a Tavily."""

    def __init__(self):
        self.client = TavilyClient(api_key=TAVILY_API_KEY)

    def search(self, query: str) -> dict:
        try:
            response = self.client.search(
                query=query,
                search_depth="basic",
                max_results=4,
                include_answer=True
            )

            results = [
                {
                    "titulo": r["title"],
                    "resumo": r["content"][:300],
                    "fonte": r["url"]
                }
                for r in response.get("results", [])
            ]

            return {
                "resposta_direta": response.get("answer", ""),
                "resultados": results
            }

        except Exception as error:
            print("ERRO NA BUSCA WEB:")
            print(error)
            return {"error": "Não foi possível realizar a busca no momento."}