import requests


class WeatherHandler:
    """Consulta o clima atual usando a API gratuita Open-Meteo."""

    # Coordenadas de Poá/SP
    LATITUDE = -23.5309
    LONGITUDE = -46.3428

    # Mapeamento de códigos de clima (WMO) para descrição em português
    WEATHER_CODES = {
        0: "céu limpo",
        1: "predominantemente limpo",
        2: "parcialmente nublado",
        3: "nublado",
        45: "com neblina",
        48: "com neblina densa",
        51: "com garoa leve",
        53: "com garoa moderada",
        55: "com garoa forte",
        61: "com chuva leve",
        63: "com chuva moderada",
        65: "com chuva forte",
        71: "com neve leve",
        80: "com pancadas de chuva",
        81: "com pancadas de chuva moderadas",
        82: "com pancadas de chuva fortes",
        95: "com tempestade",
    }

    def get_current_weather(self) -> dict | None:
        try:
            response = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": self.LATITUDE,
                    "longitude": self.LONGITUDE,
                    "current_weather": True
                },
                timeout=5
            )
            response.raise_for_status()
            data = response.json()["current_weather"]

            return {
                "temperature": data["temperature"],
                "description": self.WEATHER_CODES.get(
                    data["weathercode"], "condições variáveis"
                )
            }

        except Exception as error:
            print("ERRO NA API DE CLIMA:")
            print(error)
            return None