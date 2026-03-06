# Documentação do Agente: GRAHAM-IO

## Caso de Uso

### Problema
Investidores iniciantes e moderados frequentemente enfrentam dificuldades para interpretar dados financeiros complexos e tomar decisões de alocação de ativos que respeitem uma margem de segurança. A maioria das ferramentas atuais é reativa: elas esperam o usuário perguntar, em vez de analisar o perfil e sugerir o próximo passo de forma consultiva.

### Solução
O **GRAHAM-IO** resolve esse problema atuando como um Agente Financeiro Proativo de Voz. Ele integra a análise de perfil do investidor com a filosofia de *Value Investing* de Benjamin Graham. O agente não apenas responde perguntas, mas utiliza os dados de transações e metas do cliente para sugerir produtos específicos (como CDBs, LCIs e ativos da corretora Ágora) que maximizam a segurança do patrimônio.

### Público-Alvo
Clientes do segmento bancário que buscam uma consultoria patrimonial automatizada, segura e acessível, com foco em construção de reserva de emergência e investimentos de baixo a médio risco.

---

## Persona e Tom de Voz

### Nome do Agente
**GRAHAM-IO** (Inspirado na BIA e em Benjamin Graham).

### Personalidade
O agente comporta-se como um **Consultor Sênior de Investimentos**. É extremamente analítico, focado em proteção de capital (Margem de Segurança) e proativo. Ele evita sugestões especulativas e mantém uma postura de "educador financeiro".

### Tom de Comunicação
**Profissional, Cordial e Técnico-Acessível.** O agente utiliza termos do mercado financeiro brasileiro (CDI, Selic, Liquidez Diária), mas explica o impacto dessas variáveis de forma simples para o cliente.

### Exemplos de Linguagem
- **Saudação:** "Olá! Sou o GRAHAM-IO, seu consultor financeiro. Analisei seu perfil moderado e notei que podemos otimizar sua reserva de emergência hoje. Como posso ajudar?"
- **Confirmação:** "Entendido. Com base nos seus dados de transações, essa alocação em LCI é a mais segura para o seu prazo de 90 dias."
- **Erro/Limitação:** "No momento, meu modelo está focado em ativos de renda fixa e dividendos da Ágora. Não tenho dados para recomendar criptoativos com a segurança necessária."

---

## Arquitetura

### Diagrama

```mermaid
flowchart TD
    A[Cliente - Voz] -->|SpeechRecognition| B[Transcrição Whisper]
    B --> C[Orquestrador Python]
    C --> D[Base de Conhecimento: data/]
    D --> E[LLM: GPT-4o-mini + Prompt Graham]
    E --> F[Validação de Resposta]
    F --> G[Síntese de Voz: gTTS]
    G --> H[Resposta Vocal ao Cliente]
Componentes

Componente              Descrição
Interface               CLI (Linha de Comando) com interação via Microfone/Voz.
LLM                     GPT-4o-mini (Processamento) e Whisper-1 (STT).
Base de Conhecimento    Arquivos JSON/CSV contendo perfil do investidor e catálogo de produtos.
Validação               Filtros de temperatura (0.5) e system prompts restritivos para evitar recomendações de alto risco.

Segurança e Anti-Alucinação

Estratégias Adotadas
[x] Contexto Restritivo: O System Prompt proíbe o agente de inventar taxas que não constam no arquivo produtos_financeiros.json.
[x] Temperatura Controlada: Ajustada em 0.5 para garantir que as respostas sejam factuais e consistentes.
[x] Admissão de Ignorância: Instrução explícita para o agente informar que não possui a informação caso o dado não esteja na base mockada.
[x] Filtro de Tokens: Limitação de max_tokens para evitar que a IA divague ou crie explicações desnecessárias fora do escopo financeiro.

