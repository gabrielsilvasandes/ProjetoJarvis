from tavily import TavilyClient

from app.config.settings import TAVILY_API_KEY


class TechNewsTool:
    """Busca as manchetes de tecnologia mais recentes e relevantes, usando a Tavily."""

    def __init__(self):
        self.client = TavilyClient(api_key=TAVILY_API_KEY)

    def get_tech_headlines(self) -> dict:
        try:
            response = self.client.search(
                query="principais notícias de tecnologia hoje",
                topic="news",
                search_depth="basic",
                max_results=5,
                days=1
            )

            headlines = [
                {
                    "titulo": r["title"],
                    "resumo": r["content"][:250],
                    "fonte": r["url"]
                }
                for r in response.get("results", [])
            ]

            return {"manchetes": headlines}

        except Exception as error:
            print("ERRO NA BUSCA DE NOTÍCIAS:")
            print(error)
            return {"error": "Não foi possível obter as notícias no momento."}