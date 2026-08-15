import requests


class CurrencyTool:
    """Consulta a cotação atual do dólar e euro usando a AwesomeAPI."""

    def get_exchange_rates(self) -> dict | None:
        try:
            response = requests.get(
                "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL",
                timeout=5
            )
            response.raise_for_status()
            data = response.json()

            return {
                "dolar": round(float(data["USDBRL"]["bid"]), 2),
                "euro": round(float(data["EURBRL"]["bid"]), 2)
            }

        except Exception as error:
            print("ERRO NA API DE COTAÇÃO:")
            print(error)
            return None