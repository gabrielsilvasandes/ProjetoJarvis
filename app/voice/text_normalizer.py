import re
from num2words import num2words


class TextNormalizer:
    """Converte números, símbolos e abreviações para a forma falada,
    garantindo leitura correta e natural pela TTS."""

    # Exceções de gênero feminino para números que concordam com "hora(s)"
    HOUR_FEMININE_OVERRIDES = {
        1: "uma", 2: "duas", 21: "vinte e uma", 22: "vinte e duas"
    }

    # Frases inteiras que o motor de TTS costuma pronunciar de forma errada,
    # mesmo já escritas corretamente (ex: "graus celsius" saindo como "creros").
    # Substitui a frase completa, com pausa e acentuação, para forçar a
    # pronúncia certa. Roda por último, só ajusta o áudio, não o texto do chat.
    PHONETIC_PHRASE_OVERRIDES = {
        r'graus\s+celsius': 'graus, célsius',
        r'graus\s+farenaite': 'graus, farenaite',
    }

    def _hour_to_words(self, hour: int) -> str:
        if hour in self.HOUR_FEMININE_OVERRIDES:
            return self.HOUR_FEMININE_OVERRIDES[hour]
        return num2words(hour, lang="pt_BR")

    def _number_to_words(self, number) -> str:
        if isinstance(number, str):
            number = float(number) if '.' in number else int(number)
        if isinstance(number, float):
            return num2words(number, lang="pt_BR")
        return num2words(int(number), lang="pt_BR")

    # --- Horários ---
    # Converte horários no formato Xh ou XhYY para a forma falada
    def _normalize_time(self, text: str) -> str:
        def replace(match):
            hour = int(match.group(1))
            minute = match.group(2)

            if minute is None and hour == 12:
                return "meio-dia"
            if minute is None and hour in (0, 24):
                return "meia-noite"

            hour_words = self._hour_to_words(hour % 24)

            if minute:
                minute = int(minute)
                if minute == 0:
                    return f"{hour_words} horas"
                minute_words = self._number_to_words(minute)
                return f"{hour_words} horas e {minute_words} minutos"

            return f"{hour_words} horas"

        return re.sub(r'\b(\d{1,2})h(\d{2})?\b', replace, text)

    # --- Temperatura ---
    def _normalize_degrees(self, text: str) -> str:
        text = re.sub(
            r'(-?\d+)\s?°\s?C\b',
            lambda m: f"{self._number_to_words(int(m.group(1)))} graus celsius",
            text
        )
        text = re.sub(
            r'(-?\d+)\s?°\s?F\b',
            lambda m: f"{self._number_to_words(int(m.group(1)))} graus farenaite",
            text
        )
        # Graus sem unidade (ex: "180°" em receita, "90° de ângulo")
        text = re.sub(
            r'(-?\d+)\s?°(?!\s?[CF])',
            lambda m: f"{self._number_to_words(int(m.group(1)))} graus",
            text
        )
        text = re.sub(r'\bgraus\s+Celsius\b', 'graus celsius', text, flags=re.IGNORECASE)
        text = re.sub(r'\bgraus\s+Fahrenheit\b', 'graus farenaite', text, flags=re.IGNORECASE)
        return text

    # --- Porcentagem ---
    def _normalize_percentage(self, text: str) -> str:
        return re.sub(
            r'(\d+(?:[.,]\d+)?)\s?%',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} por cento",
            text
        )

    # --- Velocidade ---
    def _normalize_speed(self, text: str) -> str:
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?km/h',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} quilômetros por hora",
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?m/s\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} metros por segundo",
            text,
            flags=re.IGNORECASE
        )
        return text

    # --- Distância e comprimento (roda depois de velocidade, evita conflito com km/h e m/s) ---
    def _normalize_length(self, text: str) -> str:
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?km\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} quilômetros",
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?cm\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} centímetros",
            text
        )
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?mm\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} milímetros",
            text
        )
        # "m" isolado como metros (evita conflito com minutos, já tratado em _normalize_time)
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?m\b(?!in)',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} metros",
            text
        )
        return text

    # --- Peso ---
    def _normalize_weight(self, text: str) -> str:
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?kg\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} quilos",
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?mg\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} miligramas",
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?g\b(?!raus)',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} gramas",
            text
        )
        return text

    # --- Volume ---
    def _normalize_volume(self, text: str) -> str:
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?ml\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} mililitros",
            text,
            flags=re.IGNORECASE
        )
        text = re.sub(
            r'(\d+(?:[.,]\d+)?)\s?l\b',
            lambda m: f"{self._number_to_words(m.group(1).replace(',', '.'))} litros",
            text
        )
        return text

    # --- Dinheiro ---
    def _normalize_currency(self, text: str) -> str:
        def replace(match):
            value = match.group(1).replace('.', '').replace(',', '.')
            parts = value.split('.')
            reais = int(parts[0])
            centavos = int(parts[1]) if len(parts) > 1 else 0

            reais_words = f"{self._number_to_words(reais)} {'real' if reais == 1 else 'reais'}"

            if centavos > 0:
                centavos_words = f"{self._number_to_words(centavos)} {'centavo' if centavos == 1 else 'centavos'}"
                return f"{reais_words} e {centavos_words}"

            return reais_words

        return re.sub(r'R\$\s?(\d+(?:\.\d{3})*(?:,\d{2})?)', replace, text)

    # --- Sigla de UV ---
    def _normalize_uv(self, text: str) -> str:
        return re.sub(r'\bUV\b', 'raios solares', text)

    # --- Abreviações de tratamento e comuns ---
    def _normalize_abbreviations(self, text: str) -> str:
        abbreviations = {
            r'\bSr\.': 'Senhor',
            r'\bSra\.': 'Senhora',
            r'\bSrta\.': 'Senhorita',
            r'\bDr\.': 'Doutor',
            r'\bDra\.': 'Doutora',
            r'\bProf\.': 'Professor',
            r'\bProfa\.': 'Professora',
            r'\betc\.': 'etcétera',
            r'\bp\.ex\.': 'por exemplo',
        }
        for pattern, replacement in abbreviations.items():
            text = re.sub(pattern, replacement, text)
        return text

    # --- Símbolos matemáticos e conectores comuns ---
    def _normalize_symbols(self, text: str) -> str:
        text = re.sub(r'\s\+\s', ' mais ', text)
        text = re.sub(r'\s-\s', ' menos ', text)
        text = re.sub(r'\s=\s', ' igual a ', text)
        text = re.sub(r'\bR\$', 'reais', text)  # fallback, caso não tenha casado com _normalize_currency
        text = re.sub(r'&', ' e ', text)
        return text

    # --- Correção fonética final de frases problemáticas (roda por último) ---
    def _apply_phonetic_overrides(self, text: str) -> str:
        for pattern, replacement in self.PHONETIC_PHRASE_OVERRIDES.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        return text

    # Aplica todas as normalizações, na ordem correta
    def normalize(self, text: str) -> str:
        text = self._normalize_time(text)
        text = self._normalize_currency(text)      # antes de symbols, evita conflito com R$
        text = self._normalize_degrees(text)
        text = self._normalize_percentage(text)
        text = self._normalize_speed(text)          # antes de length, evita conflito com km/h e m/s
        text = self._normalize_length(text)
        text = self._normalize_weight(text)
        text = self._normalize_volume(text)
        text = self._normalize_uv(text)
        text = self._normalize_abbreviations(text)
        text = self._normalize_symbols(text)
        text = self._apply_phonetic_overrides(text)  # sempre por último
        return text