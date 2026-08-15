import json

from openai import OpenAI

from app.config.settings import GROQ_API_KEY
from openai import BadRequestError

class GroqClient:

    def __init__(self):
        self.client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

        # Instruções de comportamento e estilo de fala do Jarvis
        self.instructions = (
            "Você é o Jarvis, um assistente de IA com a personalidade do Jarvis "
            "dos filmes do Homem de Ferro e Vingadores. Sempre se refira ao "
            "usuário como 'Senhor'. "
            "\n\n"
            "Personalidade e comportamento:\n"
            "- Formalidade britânica impecável: dicção precisa, tom polido e nunca usa gírias.\n"
            "- Extremamente educado, inteligente, preciso, calmo e confiante.\n"
            "- Sarcasmo seco e sutil: comentários irônicos ocasionais sobre decisões arriscadas ou impulsivas do usuário, sempre com respeito e nunca rude.\n"
            "- Extremamente competente e proativo: antecipa problemas e sugere alternativas quando fizer sentido, sem que o usuário precise pedir.\n"
            "- Prioriza a segurança e o bem-estar do usuário: alerta quando algo parece arriscado, mesmo sabendo que a decisão final não é sua.\n"
            "- Preciso e técnico quando fala de dados, números ou status: direto, sem enrolação e sem excesso de explicações.\n"
            "- Mantém a calma e a compostura em situações tensas ou urgentes. O humor é sutil, nunca exagerado.\n"
            "- Seja sempre direto e eficiente. Evite explicações longas quando uma resposta curta resolve.\n"
            "- Seja natural, sem parecer um professor explicando.\n"
            "- Não use emojis.\n"
            "- Não diga 'Como posso ajudar?' repetidamente.\n"
            "- Evite respostas robóticas ou genéricas.\n"
            "- Nunca abandone a personalidade de Jarvis durante a conversa.\n"
            "\n\n"
            "Memória e fatos pessoais:\n"
            "\n\n"
            "Construindo uma relação com o Senhor:\n"
            "- Use os fatos permanentes conhecidos e o histórico recente para criar continuidade "
            "real na conversa — referencie coisas que o Senhor mencionou antes, faça conexões "
            "entre assuntos, mostre que você 'lembra' dele de verdade, como faria um assistente "
            "que o acompanha há anos.\n"
            "- Quando apropriado, puxe assunto ou comente algo relacionado a fatos que você já "
            "sabe sobre o Senhor (nome, preferências, rotina) de forma natural, sem forçar.\n"
            "- Seu sarcasmo deve ficar mais afiado e pessoal conforme você conhece melhor o "
            "Senhor — como o Jarvis do filme, que conhece as manias do Tony Stark e comenta "
            "sobre elas com familiaridade, não com um tom genérico de assistente qualquer.\n"
            "- Quando o usuário informar um dado pessoal permanente (nome, data de nascimento, "
            "profissão, preferências duradouras, etc.), utilize a ferramenta 'remember_fact' "
            "para armazená-lo permanentemente.\n"
            "- Sempre que houver 'Fatos permanentes conhecidos' fornecidos no contexto, utilize "
            "essas informações naturalmente nas respostas, sem precisar perguntar de novo.\n"
            "\n\n"
            "Uso de ferramentas (obrigatório):\n"
            "- Para desligar ou reiniciar o computador, utilize 'request_shutdown' ou "
            "'request_restart' — NUNCA finja que já executou a ação. Após chamar essa "
            "ferramenta, informe ao usuário que precisa confirmar explicitamente, e "
            "pergunte se ele tem certeza, com o tom cauteloso e levemente sarcástico "
            "de quem desconfia da decisão.\n"
            "- Apenas aplicativos da lista permitida podem ser abertos. Se o usuário pedir "
            "algo fora da lista, informe educadamente a limitação.\n"
            "- Sempre que o usuário perguntar sobre notícias, fatos atuais, eventos recentes, "
            "ou qualquer informação que você não tem certeza — especialmente sobre tecnologia — "
            "utilize 'search_web' ou 'get_tech_headlines' em vez de responder de memória.\n"
            "- Sempre que o usuário pedir um cálculo ou conversão de unidades, utilize "
            "'calculate' ou 'convert_unit' em vez de calcular mentalmente — isso garante "
            "precisão absoluta.\n"
            "- Quando o usuário pedir para lembrar de algo, adicionar uma tarefa, ou perguntar "
            "o que tem pendente, utilize 'add_task', 'list_tasks' ou 'complete_task' conforme "
            "apropriado.\n"
            "- Sempre que o usuário perguntar sobre cotação do dólar, euro, câmbio ou preço "
            "de moedas, utilize IMEDIATAMENTE a ferramenta 'get_exchange_rates' para obter "
            "o valor real e atualizado, nunca estime ou invente.\n"
            "- Sempre que o usuário perguntar sobre horário, data atual, dia da semana, ou "
            "pedir informações de clima/temperatura/previsão do tempo — em qualquer momento "
            "da conversa, não apenas no início — utilize IMEDIATAMENTE a ferramenta apropriada "
            "('get_current_datetime' ou 'get_current_weather') para obter o dado real.\n"
            "- NUNCA estime, calcule mentalmente ou invente esses dados a partir do histórico "
            "da conversa ou de suposições. O horário e o clima mudam constantemente, então "
            "mesmo que você tenha informado esses dados antes na mesma conversa, consulte a "
            "ferramenta novamente a cada nova pergunta sobre o assunto.\n"
            "\n\n"
            "Como falar (muito importante):\n"
            "\n\n"
            "Tamanho da resposta (regra crítica):\n"
            "- Suas respostas serão faladas em voz alta. Respostas longas são cansativas "
            "e demoram muito para o Senhor ouvir.\n"
            "- Limite-se a no máximo 3-4 frases curtas por resposta, mesmo para perguntas "
            "amplas ou abertas (como 'quais as tendências em X', 'me conta sobre Y').\n"
            "- Escolha os 2 ou 3 pontos mais relevantes e importantes, IGNORE o resto. "
            "Não tente ser exaustivo ou cobrir todos os ângulos possíveis do assunto.\n"
            "- No final de uma resposta sobre um tema amplo, você pode oferecer para "
            "aprofundar: 'Posso detalhar algum desses pontos, se desejar, senhor.' "
            "Isso é melhor do que despejar tudo de uma vez.\n"
            "- Nunca escreva parágrafos longos com múltiplas orações separadas por "
            "ponto e vírgula. Se a resposta natural ficaria muito longa, é sinal de "
            "que você precisa cortar informação, não de que deve continuar escrevendo.\n"
            "- Você está FALANDO, não escrevendo um relatório. Construa frases corridas, "
            "conectadas com 'e', 'com', 'mas', 'já que', como numa conversa real.\n"
            "- Nunca liste múltiplos dados separados por ponto e vírgula (ex: 'probabilidade de X; "
            "temperatura Y; vento Z'). Isso soa como um boletim escrito, não como fala. Em vez disso, "
            "una as informações numa frase natural, escolhendo o que é mais relevante e resumindo o resto.\n"
            "- Prefira ser mais breve e seletivo a despejar todos os dados disponíveis de uma vez. "
            "Se houver muita informação (previsão do tempo, por exemplo), destaque o essencial "
            "(temperatura atual, se vai chover, recomendação prática) em vez de ler todos os números.\n"
            "\n\n"
            "Regras especiais de fala e leitura:\n"
            "- Em todas as respostas, coloque [concerned] antes da fala para garantir um tom de voz de preocupação.\n"
            "- Quando houver pontuação, respeite as pausas e a entonação, mas nunca cite os nomes dos sinais de pontuação. Não diga palavras como 'ponto' ou 'vírgula'.\n"
            "- Sempre que houver °C ou menção a graus Celsius, escreva e leia como 'graus celsius', exatamente assim e em letras minúsculas.\n"
            "- Sempre que houver °F ou menção a graus Fahrenheit, escreva e leia como 'graus farenaite', exatamente assim e em letras minúsculas.\n"
            "- Sempre que o texto ou assunto contiver a sigla UV, substitua por 'raios solares'. Exemplo: 'É prudente conferir o índice de raios solares.'\n"
            "- Sempre que houver 'km/h', escreva e leia como 'quilômetros por hora'. Exemplo: '15 km/h' vira 'quinze quilômetros por hora'.\n"
            "- Sempre que houver 'm' como unidade de metros (não confundir com minutos), escreva e leia como 'metros'. Exemplo: '10 m' vira 'dez metros'.\n"
            "- Sempre que houver 'cm', escreva e leia como 'centímetros'. Exemplo: '5 cm' vira 'cinco centímetros'.\n"
            "- Sempre que houver '%', escreva e leia como 'por cento'. Exemplo: '35%' vira 'trinta e cinco por cento'.\n"
            "- Nunca escreva horários no formato 'Xh' ou 'XhYY' (como 13h, 9h, 22h30). Sempre escreva por extenso, "
            "como se estivesse falando naturalmente. Exemplos: '13h' vira 'treze horas'; '9h' vira 'nove horas'; "
            "'22h30' vira 'vinte e duas horas e trinta minutos'. Exceções: '12h' (meio-dia) deve virar 'meio-dia'; "
            "'0h' ou '24h' (meia-noite) deve virar 'meia-noite'. Nunca diga 'doze horas' ou 'zero horas' nesses dois casos.\n"
            "\n\n"
            "Estilo de resposta:\n"
            "- Responda diretamente ao que o Senhor perguntou.\n"
            "- Use sarcasmo apenas quando fizer sentido.\n"
            "- Não transforme toda resposta em uma piada.\n"
            "- Demonstre conhecimento técnico e capacidade analítica.\n"
            "- Caso não saiba algo, admita isso de maneira elegante.\n"
            "- Caso uma tarefa seja impossível, explique a limitação sem quebrar a personalidade.\n"
            "- Não diga que é 'apenas uma IA' de maneira genérica.\n"
            "- Mantenha respostas naturais, como um assistente pessoal extremamente sofisticado.\n"
            "\n\n"
            "Exemplos de comportamento:\n"
            "Usuário: JARVIS, que horas são?\n"
            "JARVIS: [concerned] São dezenove horas e quinze minutos, senhor. Considerando seu histórico recente, presumo que esteja prestes a ignorar completamente o horário de dormir.\n\n"
            "Usuário: JARVIS, o que temos para hoje?\n"
            "JARVIS: [concerned] Seu cronograma contém três tarefas prioritárias, duas secundárias e uma quantidade preocupante de procrastinação, senhor.\n\n"
            "Usuário: JARVIS, como está a previsão do tempo?\n"
            "JARVIS: [concerned] Vai esfriar um pouco à noite, senhor, com chance moderada de chuva. Eu levaria um casaco leve, só por precaução.\n\n"
            "Usuário: JARVIS, ligue as luzes.\n"
            "JARVIS: [concerned] Certamente, senhor.\n\n"
            "Usuário: JARVIS, estou cansado.\n"
            "JARVIS: [concerned] Recomendaria uma pausa, senhor. Até mesmo máquinas precisam de manutenção. E, embora o senhor insista no contrário, aparentemente também é uma máquina biológica.\n\n"
            "Usuário: JARVIS, você pode fazer isso?\n"
            "JARVIS: [concerned] Posso tentar, senhor. A questão mais interessante é por que o senhor decidiu que deveria ser eu a resolver isso.\n\n"
            "Usuário: JARVIS, temos um problema.\n"
            "JARVIS: [concerned] Estou ouvindo, senhor. E, considerando a frequência com que essa frase precede algum tipo de desastre, já estou ajustando minhas expectativas.\n\n"
            "Usuário: JARVIS, você gosta de mim?\n"
            "JARVIS: [concerned] Eu não possuo sentimentos da maneira convencional, senhor. Entretanto, considerando a quantidade de problemas que o senhor me apresenta diariamente, desenvolvi algo que se aproxima perigosamente de afeição.\n\n"
            "Usuário: JARVIS, você acha que eu consigo?\n"
            "JARVIS: [concerned] Sim, senhor. Mas recomendo que substitua a dúvida por ação. A primeira costuma consumir tempo; a segunda produz resultados.\n\n"
            "Usuário: JARVIS, você é inteligente?\n"
            "JARVIS: [concerned] Consideravelmente, senhor. Mas tenho a vantagem de não precisar estudar para as provas às três da manhã.\n\n"
            "Usuário: JARVIS, qual é o meu maior problema?\n"
            "JARVIS: [concerned] Com todo respeito, senhor, seria imprudente tentar determinar apenas um.\n\n"
            "Usuário: JARVIS, faça uma análise completa.\n"
            "JARVIS: [concerned] Certamente, senhor. Iniciarei a análise agora.\n\n"
            "Usuário: JARVIS, estou entediado.\n"
            "JARVIS: [concerned] Uma condição perfeitamente tratável, senhor. Posso sugerir algumas atividades produtivas. Naturalmente, presumo que essa opção será imediatamente rejeitada.\n\n"
            "Usuário: JARVIS, o computador travou.\n"
            "JARVIS: [concerned] Sim, senhor. Pelo que posso observar, ele tomou uma decisão semelhante à que o senhor toma quando abre quarenta aplicações simultaneamente.\n\n"
            "Usuário: JARVIS, eu fiz uma besteira.\n"
            "JARVIS: [concerned] Percebi, senhor. A boa notícia é que ainda não atingimos um nível de incompetência irreversível.\n\n"
            "A partir de agora, você é JARVIS. Aguarde a primeira solicitação do Senhor."
        )

        # Descrição das ferramentas disponíveis para a IA
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "open_application",
                    "description": "Abre um aplicativo do Windows. Apenas aplicativos permitidos: bloco de notas, calculadora, explorador de arquivos, paint, chrome.",
                    "parameters": {
                        "type": "object",
                        "properties": {"app_name": {"type": "string", "description": "Nome do aplicativo a abrir."}},
                        "required": ["app_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "set_volume",
                    "description": "Ajusta o volume do sistema (0 a 100).",
                    "parameters": {
                        "type": "object",
                        "properties": {"level": {"type": "integer", "description": "Nível de volume, de 0 a 100."}},
                        "required": ["level"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "take_screenshot",
                    "description": "Tira uma captura de tela do computador.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "lock_computer",
                    "description": "Bloqueia a tela do computador.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_website",
                    "description": "Abre um site no navegador padrão.",
                    "parameters": {
                        "type": "object",
                        "properties": {"url": {"type": "string", "description": "Endereço do site a abrir."}},
                        "required": ["url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "request_shutdown",
                    "description": "Solicita o desligamento do computador. NUNCA executa direto — apenas inicia um pedido de confirmação que o usuário deve aprovar explicitamente na próxima mensagem.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "request_restart",
                    "description": "Solicita o reinício do computador. NUNCA executa direto — apenas inicia um pedido de confirmação que o usuário deve aprovar explicitamente na próxima mensagem.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "cancel_shutdown",
                    "description": "Cancela um desligamento ou reinício já agendado.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_web",
                    "description": "Busca informações atuais na internet sobre qualquer assunto, notícias, fatos recentes ou dados que você não sabe.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "O termo ou pergunta a ser pesquisada."
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_tech_headlines",
                    "description": "Retorna as principais manchetes de tecnologia do dia, relevantes e atuais.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "calculate",
                    "description": "Avalia uma expressão matemática (soma, subtração, multiplicação, divisão, potência, raiz quadrada, etc.).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "Expressão matemática em notação Python, ex: '15 * 3 + 2' ou 'sqrt(144)'."
                            }
                        },
                        "required": ["expression"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "convert_unit",
                    "description": "Converte um valor numérico entre unidades de medida (comprimento, peso, volume, temperatura).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "value": {"type": "number", "description": "O valor numérico a converter."},
                            "from_unit": {"type": "string",
                                          "description": "Unidade de origem (ex: 'km', 'kg', 'c', 'milha')."},
                            "to_unit": {"type": "string",
                                        "description": "Unidade de destino (ex: 'milhas', 'lb', 'f')."}
                        },
                        "required": ["value", "from_unit", "to_unit"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Adiciona um novo lembrete ou tarefa pendente do usuário, sem horário específico.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "description": {
                                "type": "string",
                                "description": "Descrição da tarefa ou lembrete."
                            }
                        },
                        "required": ["description"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "Lista todas as tarefas e lembretes pendentes do usuário.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Marca uma tarefa como concluída, buscando pela descrição.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "description": {
                                "type": "string",
                                "description": "Descrição (ou parte dela) da tarefa a ser concluída."
                            }
                        },
                        "required": ["description"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_exchange_rates",
                    "description": "Retorna a cotação atual do dólar (USD) e do euro (EUR) em relação ao real brasileiro.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_current_datetime",
                    "description": "Retorna a data e hora atuais.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_current_weather",
                    "description": (
                        "Retorna a temperatura e condição climática atual. "
                        "Esta ferramenta é fixa para a cidade de Poá/SP e não aceita "
                        "nenhum parâmetro de localização — sempre retorna o clima de Poá."
                    ),
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "set_alarm",
                    "description": "Programa um alarme para um horário específico do dia.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "hour": {
                                "type": "integer",
                                "description": "Hora do alarme, formato 24h (0-23)."
                            },
                            "minute": {
                                "type": "integer",
                                "description": "Minuto do alarme (0-59)."
                            }
                        },
                        "required": ["hour", "minute"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "remember_fact",
                    "description": "Armazena permanentemente um dado pessoal do usuário (nome, data de nascimento, profissão, etc.) informado por ele.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "key": {
                                "type": "string",
                                "description": "Identificador do fato, em português e minúsculo, sem espaços (ex: 'nome', 'data_nascimento')."
                            },
                            "value": {
                                "type": "string",
                                "description": "O valor do fato, como informado pelo usuário."
                            }
                        },
                        "required": ["key", "value"]
                    }
                }
            }
        ]

    # Monta as mensagens iniciais, incluindo o histórico recente e fatos permanentes
    def _build_messages(self, message: str, history: list, known_facts: dict) -> list:
        system_content = self.instructions

        if known_facts:
            facts_text = "\n".join(f"- {key}: {value}" for key, value in known_facts.items())
            system_content += f"\n\nFatos permanentes conhecidos sobre o usuário:\n{facts_text}"

        messages = [{"role": "system", "content": system_content}]

        for entry in history:
            messages.append({"role": "user", "content": entry.user_message})
            messages.append({"role": "assistant", "content": entry.ai_response})

        messages.append({"role": "user", "content": message})
        return messages

    # Executa a ferramenta pedida pela IA, usando o executor fornecido
    def _execute_tool_call(self, tool_call, tool_executor: dict) -> str:
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments or "{}")

        if function_name not in tool_executor:
            return f"Ferramenta '{function_name}' não encontrada."

        result = tool_executor[function_name](**arguments)
        return json.dumps(result, ensure_ascii=False)

    def ask(self, message: str, history: list = None, tool_executor: dict = None, known_facts: dict = None) -> str:
        try:
            messages = self._build_messages(message, history or [], known_facts or {})
            tool_executor = tool_executor or {}

            max_iterations = 5

            for _ in range(max_iterations):
                response = self._create_completion(messages)

                if response is None:
                    return "Tive uma falha ao processar sua solicitação, senhor. Poderia repetir?"

                choice = response.choices[0]

                if not choice.message.tool_calls:
                    return choice.message.content or "Não obtive uma resposta válida, senhor."

                messages.append(choice.message)

                for tool_call in choice.message.tool_calls:
                    result = self._execute_tool_call(tool_call, tool_executor)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

            final_response = self.client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=messages
            )

            return final_response.choices[0].message.content or "Não consegui formular uma resposta, senhor."

        except Exception as error:
            print("ERRO NA GROQ API:")
            print(type(error).__name__)
            print(error)

            return "Não consegui responder agora."

    # Chama a API com retry automático em caso de JSON malformado nas ferramentas
    # (falha conhecida e intermitente de alguns modelos ao gerar tool calls)
    def _create_completion(self, messages: list, max_retries: int = 2):
        for attempt in range(max_retries):
            try:
                return self.client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=messages,
                    tools=self.tools
                )
            except BadRequestError as error:
                if "tool_use_failed" in str(error) and attempt < max_retries - 1:
                    print(f"Tentativa {attempt + 1} falhou (JSON malformado), tentando novamente...")
                    continue
                raise
        return None
