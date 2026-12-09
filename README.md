# JARVIS 3.0 - Assistente Virtual por Voz

Assistente virtual em Python inspirado no J.A.R.V.I.S., com voz e personalidade próprias. Você conversa com ele por voz ou texto, e ele sempre responde falando.

Projeto desenvolvido por **Gabriel Silva Sandes** durante o curso Técnico em Informática da ETEC de Itaquaquecetuba e apresentado ao público na **Expo Alto Tietê**, em Itaquaquecetuba (SP).

## Funcionalidades

- **Conversa por voz e por texto:** você escolhe como falar com ele.
- **Resposta sempre por voz:** o assistente responde falando, com voz e personalidade configuradas.
- **Pesquisa em tempo real:** busca informações atuais, por comando de voz ou mensagem.
- **Clima:** consulta as condições do tempo.
- **Hora:** informa o horário atual.
- **Memória:** guarda informações que você pede para ele lembrar.
- **Alarmes no Windows:** programa alarmes no sistema.
- **YouTube:** abre o YouTube já com o vídeo pedido.
- **Personalidade:** respostas e tom inspirados no personagem, definidos em arquivos do próprio repositório.

## Tecnologias

- **Python**
- **Qt (Qt Creator)** para a interface, desenvolvido no **PyCharm**
- **Duas APIs de IA:** [nome da API 1] e [nome da API 2]
- **Git e GitHub** para controle de versão
- **Claude (IA)** como ferramenta de apoio durante o desenvolvimento

## Estrutura do projeto

```
ProjetoJarvis/
├── app/               # código do assistente
├── tests/             # testes
├── main.py            # ponto de entrada
├── requirements.txt   # dependências
├── LICENSE            # licença MIT
└── README.md
```

## Como executar

**Requisitos**
- Windows (os alarmes usam recursos do sistema)
- Python [versão]
- Microfone e caixas de som
- Chaves das APIs de IA usadas pelo projeto

**Passo a passo**

1. Clone o repositório:
   ```bash
   git clone https://github.com/gabrielsilvasandes/ProjetoJarvis.git
   cd ProjetoJarvis
   ```
2. (Recomendado) Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure suas chaves de API: [explique onde colocar, por exemplo arquivo `.env` ou variável de ambiente].
5. Execute:
   ```bash
   python main.py
   ```

> **Atenção:** nunca envie suas chaves de API para o GitHub. Mantenha-as em um arquivo ignorado pelo Git (como `.env` listado no `.gitignore`).

## Autoria e contexto

- O código foi **desenvolvido por mim**, Gabriel Silva Sandes.
- A apresentação na Expo Alto Tietê foi feita **em dupla**.
- Usei o Claude como ferramenta de apoio ao desenvolvimento, e o projeto foi construído, testado e ajustado por mim.

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).

## Contato

- LinkedIn: [Gabriel Silva Sandes](https://www.linkedin.com/in/gabriel-silvasandes-9758a6386)
- GitHub: [gabrielsilvasandes](https://github.com/gabrielsilvasandes)
