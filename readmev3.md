# 🏦 GRAHAM-IO v0.3.3: Inteligência Patrimonial On-Premise

O **GRAHAM-IO** é um consultor financeiro cognitivo desenvolvido para o ecossistema Bradesco/Ágora. Diferente de chatbots convencionais, ele opera sob uma arquitetura **Edge-Computing**, onde o processamento de voz, linguagem natural e análise de dados sensíveis ocorre 100% de forma local, garantindo conformidade com a LGPD e soberania de dados.

## 🎯 Objetivo do Projeto

Transformar dados estáticos de investidores (JSON/CSV) em uma experiência conversacional fluida e segura, pautada nos princípios de *Value Investing* de Benjamin Graham (Margem de Segurança e Valor Intrínseco).

---

## 🏗️ Arquitetura Técnica (Stack Local)

| Camada | Tecnologia | Papel no Projeto |
| --- | --- | --- |
| **Interface** | Streamlit | Dashboard interativo e gestão de estado do chat. |
| **Escuta (STT)** | Faster-Whisper (Model: `Small`) | Transcrição de áudio via microfone com precisão otimizada para PT-BR. |
| **Cérebro (LLM)** | Llama 3.1 via Ollama | Motor de raciocínio que aplica o System Prompt e regras de negócio. |
| **Fala (TTS)** | Edge-TTS (Antônio Neural) | Síntese de voz com entonação serena e profissional de mentor. |
| **Dados** | Pandas + JSON | ETL local para cálculo de saldo real e carregamento de perfis. |

---

## 🚀 Funcionalidades Principais

* **Identidade Graham:** Rigoroso filtro de escopo. A IA recusa temas fora da consultoria patrimonial (Culinária, História Geral, Suporte Técnico).
* **Análise Transacional:** O sistema lê arquivos `transacoes.csv` em tempo real, calculando o saldo líquido (Entradas - Saídas) para embasar as recomendações.
* **Voz Ativa:** Interação natural via microfone usando o componente `mic-recorder`, com filtro VAD para redução de ruído.
* **Multi-Cliente:** Dashboard dinâmico que altera o contexto da IA instantaneamente ao selecionar diferentes perfis na barra lateral.

---

## 📁 Estrutura de Diretórios

```bash
NOVA-BIA/
├── data/                       # Base de dados sensíveis
│   ├── produtos_financeiros.json # Catálogo oficial da corretora
│   ├── carlos_heitor/          # Pasta por cliente
│   │   ├── perfil_investidor.json
│   │   └── transacoes.csv
│   └── output.mp3              # Cache da última resposta em áudio
├── system_prompt.txt           # Regras de negócio e personalidade da IA
├── GRAHAM-IO_v033.py           # Script principal do sistema
└── requirements.txt            # Dependências (Ollama, Streamlit, etc)

```

---

## 🔧 Configuração e Instalação

1. **Requisitos de Sistema:**
* Python 3.10+
* Ollama instalado com o modelo `llama3.1`.


2. **Instalação de Dependências:**
```powershell
pip install streamlit ollama faster-whisper edge-tts pandas streamlit-mic-recorder

```


3. **Execução:**
```powershell
streamlit run GRAHAM-IO_v033.py

```



---

## 📝 Regras de Negócio (System Prompt)

O agente é instruído a:

1. Priorizar **Reserva de Emergência** se o saldo estiver negativo.
2. Consultar apenas o **Catálogo de Produtos** validado.
3. Limpar respostas para no máximo **40 palavras** (ideal para audição).
4. Negar alucinações sobre produtos inexistentes.

---

**Desenvolvido por:** [Seu Nome/Grupo]
**Bootcamp:** DIO - Inteligência Artificial para Bancos.

