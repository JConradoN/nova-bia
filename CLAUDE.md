# CLAUDE.md — nova-bia / GRAHAM-IO
> Contexto para o Claude Code. Leia antes de qualquer ação neste projeto.

---

## 🧭 Identidade do Projeto

**Nome:** GRAHAM-IO
**Alias de pasta:** `nova-bia` (nome histórico da BIA, mantido por compatibilidade)
**Origem:** Bootcamp DIO — Inteligência Artificial para Bancos
**Status:** Ativo — portfólio / apresentação final
**Dono:** Conrado Nogueira | GitHub: JConradoN

---

## 🎯 O Que Este Projeto Faz

Agente financeiro de voz com interface Streamlit. O usuário seleciona um cliente na sidebar, faz uma pergunta por voz ou texto, e o agente responde com análise patrimonial baseada nos dados reais do cliente (JSON + CSV), aplicando a filosofia de Benjamin Graham (Margem de Segurança, Valor Intrínseco).

**Fluxo principal:**
```
Microfone → Whisper (STT) → Ollama/Llama 3.1 + System Prompt → Edge-TTS (voz) → Streamlit
```

---

## 🏗️ Stack Técnica

| Camada | Tecnologia |
|--------|-----------|
| Interface | Streamlit + streamlit-mic-recorder |
| STT (voz → texto) | faster-whisper (modelo `small`, CPU, int8) |
| LLM | Llama 3.1 via Ollama (local, on-premise) |
| TTS (texto → voz) | edge-tts (`pt-BR-AntonioNeural`) |
| Dados | Pandas (CSV) + JSON |

**Requisitos de sistema:**
- Python 3.10+
- Ollama instalado com `llama3.1` puxado (`ollama pull llama3.1`)
- Microfone disponível

**Instalar dependências:**
```bash
pip install streamlit ollama faster-whisper edge-tts pandas streamlit-mic-recorder
```

**Executar:**
```bash
streamlit run GRAHAM-IO_v023.py
```

---

## 📁 Estrutura de Diretórios

```
nova-bia/
├── GRAHAM-IO_v023.py          # ← VERSÃO ATUAL (entry point)
├── GRAHAM-IO_v017..v022.py    # versões anteriores (NÃO apagar ainda)
├── main_com_chave.py          # versão antiga com chave OpenAI hardcoded
├── system_prompt.txt          # system prompt externo (lido em runtime)
├── readmev3.md                # README público do projeto
├── data/                      # base de dados sensíveis dos clientes
│   ├── produtos_financeiros.json   # catálogo oficial (fonte da verdade)
│   ├── output.mp3             # cache do último áudio gerado
│   ├── carlos_heitor/
│   ├── dio_mio/
│   ├── joao_silva/
│   ├── lucia_vasconcelos/
│   ├── maria_chaves/
│   └── paulo_mauricio/
│       ├── perfil_investidor.json
│       ├── transacoes.csv
│       └── log_auditoria*.txt
├── docs/                      # documentação do bootcamp
│   ├── 01-documentacao-agente.md
│   ├── 02-base-conhecimento.md
│   ├── 03-prompts.md
│   ├── 04-metricas.md
│   ├── 05-pitch.md
│   └── 06-Visao.md
└── OLD/                       # histórico antigo (OpenAI API) — não mexer
```

---

## ⚠️ Regras Críticas

### NÃO FAZER
- **Não colocar chave de API hardcoded** no código. `main_com_chave.py` e `GRAHAM-IO_v017_com_chave.py` existem com chaves — nunca replicar esse padrão.
- **Não alterar `system_prompt.txt` sem revisão** — é a regra de negócio central do agente.
- **Não modificar `data/produtos_financeiros.json` sem intenção explícita** — é a fonte da verdade do catálogo.
- **Não apagar versões v017–v022** ainda — histórico do bootcamp, pode ser exigido na apresentação.
- **Não usar `BASE_DIR` hardcoded** apontando para o OneDrive do Windows (`C:\Users\morph\...`). O projeto agora vive em `~/dev/portfolio/nova-bia` no WSL2.

### DEVE FAZER
- Ao criar nova versão, incrementar número (ex: v024) e manter as anteriores.
- Qualquer variável sensível (chave API, se usada) deve vir de variável de ambiente ou arquivo `.env` + `.gitignore`.
- Ao rodar no WSL2, garantir que os caminhos usam `os.path` relativo ao script, não caminhos Windows absolutos.

---

## 🔧 Problema de Caminho (WSL2)

O `GRAHAM-IO_v023.py` ainda tem `BASE_DIR` apontando para o OneDrive Windows:
```python
BASE_DIR = r"C:\Users\morph\OneDrive\Documentos\Python\DIO\NOVA-BIA"
```

**Fix necessário** para rodar no WSL2:
```python
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROMPT_FILE = os.path.join(BASE_DIR, "system_prompt.txt")
```

---

## 🧠 Lógica de Negócio do Agente

O `system_prompt.txt` instrui o LLM a:

1. **Saldo negativo** → Priorizar quitação de dívidas + CDB Pós-Fixado para reserva
2. **Saldo positivo** → Sugerir produtos do `produtos_financeiros.json` compatíveis com o perfil do cliente
3. **Fora de escopo** (culinária, senhas, história geral) → Recusar educadamente e redirecionar
4. **Produto inexistente** → Negar e sugerir alternativa do catálogo (anti-alucinação)
5. **Respostas ≤ 40 palavras** — otimizado para leitura em voz

**Perfis de clientes disponíveis (dados mock):**
- `joao_silva` — Moderado, objetivo: reserva de emergência
- `maria_chaves`, `lucia_vasconcelos`, `carlos_heitor`, `paulo_mauricio`, `dio_mio`

---

## 📦 Catálogo de Produtos (resumo)

| Produto | Categoria | Risco | Nota Graham |
|---------|-----------|-------|-------------|
| CDB Pós-Fixado Bradesco | Renda Fixa | Baixo | Reserva de emergência |
| LCI Imobiliário Ágora | Renda Fixa | Baixo | Boa + isento IR |
| Tesouro IPCA+ 2035 | Tesouro Direto | Mínimo | Ideal para longo prazo |
| Ação BBDC4 | Renda Variável | Médio | Avaliar preço vs valor |
| COE Global Tech | Estruturado | Médio/Alto | Cuidado com taxas |
| Título de Capitalização | Sorteio | Médio | Graham desaconselha |

---

## 📋 Estado Atual e Pendências

### Feito
- [x] Migração para LLM local (Ollama/Llama 3.1) — sem custo de API
- [x] STT local com faster-whisper (VAD ativo, otimizado PT-BR)
- [x] TTS com edge-tts (voz neural `AntonioNeural`)
- [x] Multi-cliente via sidebar dinâmica
- [x] System prompt externo (`system_prompt.txt`) isolado do código
- [x] Grounding no catálogo JSON (anti-alucinação)

### Pendente
- [ ] Corrigir `BASE_DIR` hardcoded para caminho relativo (WSL2)
- [ ] Criar `requirements.txt` (ausente no projeto)
- [ ] Criar `.env` + `.gitignore` para qualquer variável sensível futura
- [ ] Configurar Git (`git init`, primeiro commit)
- [ ] Verificar se `GRAHAM-IO_v023.py` é realmente a versão final ou se `v033` mencionada no README existe

---

## 🗂️ Histórico de Versões (Resumo)

| Versões | Marco |
|---------|-------|
| v001–v007 | Loop de voz, integração OpenAI API, logs de auditoria |
| v008–v012 | Migração para Streamlit, dashboards |
| v013–v016 | Estabilidade de áudio (Base64), System Prompt externo |
| v017 | Versão "master" do bootcamp (OpenAI) |
| v018–v022 | Migração para Ollama (local) |
| **v023** | **Versão atual no repo WSL2** |

> ⚠️ O README menciona `v033` como versão final — verificar se existe versão mais recente ainda no OneDrive Windows antes de apagar.

---

## 🔗 Referências

- Docs do projeto: `docs/01-documentacao-agente.md` a `docs/06-Visao.md`
- README público: `readmev3.md`
- System prompt: `system_prompt.txt`
- Bootcamp: DIO — IA para Bancos
