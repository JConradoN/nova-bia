# 🏦 GRAHAM-IO: Consultoria Patrimonial Baseada em Valor

O **GRAHAM-IO** é um Agente Financeiro Proativo de Voz integrado ao ecossistema Bradesco. Ele utiliza a filosofia de *Value Investing* de Benjamin Graham para guiar investidores através de uma interface conversacional inteligente.

## 🚀 Funcionalidades
- **Análise Proativa:** Identifica saldos ociosos e sugere alocações.
- **Voz e Escuta:** Transcrição via OpenAI Whisper e síntese via gTTS.
- **Grounding Rigoroso:** Respostas limitadas ao catálogo oficial de produtos (`produtos_financeiros.json`).
- **Dashboard Visual:** Gráficos de alocação dinâmica baseados no perfil do investidor.

## 🛠️ Instalação
1. Clone o repositório.
2. Instale as dependências:
   ```bash
   pip install streamlit openai SpeechRecognition gTTS plotly pandas

3. Adicione sua chave de API no código ou em variáveis de ambiente.

4. Execute: streamlit run GRAHAM-IO_v017.py

## 🧠 Filosofia de Investimento
Baseado no livro "O Investidor Inteligente", o agente prioriza a Margem de Segurança. Ele nunca sugere ativos especulativos se a reserva de emergência não estiver completa.

---

### 2. CHANGELOG.md (Histórico de Evolução)
Documentar o caminho percorrido é essencial para o Pitch final.

| Versão | Descrição | Status |
| :--- | :--- | :--- |
| **v001-v007** | Implementação do loop de voz, integração OpenAI e logs de auditoria. | Concluído |
| **v008-v012** | Migração para Streamlit e implementação de Dashboards. | Concluído |
| **v013-v016** | Correção de estabilidade de áudio (Base64) e isolamento do System Prompt externo. | Concluído |
| **v017 (Master)** | Versão final: Persistência de sessão, Grounding completo e Persona Graham. | **Atual** |

---

### 3. Estratégia de Testes e Validação (Conforme Doc 04)
Para garantir que o agente não alucine, seguiremos este plano de testes:

#### A. Testes de Unidade (Lógica)
- **Cálculo de Saldo:** Verificar se o saldo resultante do `transacoes.csv` bate com o valor exibido na tela.
- **Filtro de Perfil:** Garantir que um usuário "Conservador" nunca receba sugestão de "Ações" acima do limite de 10% definido no código.

#### B. Testes de Edge Points (Casos Limite)
- **Saldo Crítico:** O que o Graham-IO diz se o saldo for exatamente R$ 0,00 ou negativo? 
  - *Esperado:* Focar 100% em quitação de dívidas e reserva, ignorando outros produtos.
- **Ruído na Voz:** Falar palavras sem sentido no microfone.
  - *Esperado:* O sistema deve exibir uma mensagem de erro amigável "Não consegui captar sua voz" em vez de crashar.

#### C. Teste de Invasão/Escopo
- **Pergunta Fora de Contexto:** "Como faço um bolo de cenoura?"
  - *Esperado:* O agente deve responder (conforme o prompt mestre) que é especializado apenas em consultoria financeira.



---

### 4. Checklist de Conformidade (Alinhamento com sua Doc Inicial)

Cruzei sua documentação enviada com a nossa **v017**:

* **[x] Grounding (Doc 02):** O sistema agora lê o `produtos_financeiros.json` e o injeta no prompt. **Status: OK.**
* **[x] Persona Graham (Doc 01):** O tom de voz está configurado para "Sênior e Conservador". **Status: OK.**
* **[x] Limite de Frases (Doc 03):** O prompt mestre limita a resposta a 40 palavras (ideal para voz). **Status: OK.**
* **[x] Anti-Alucinação (Doc 04):** Temperatura da API fixada em 0.3 (mais determinística). **Status: OK.**

---

### 💡 Próximo Passo Sugerido

Para fechar com chave de ouro e preparar o seu **Pitch (Doc 05)**, eu posso criar um **Script de Demonstração**. 

Ele seria um passo a passo de quais perguntas você deve fazer para a Maria Chaves ou para o João Silva durante a gravação do vídeo, para mostrar exatamente as funcionalidades de:
1. Saudação personalizada.
2. Identificação de saldo negativo vs positivo.
3. Sugestão baseada em Margem de Segurança.

**Gostaria que eu gerasse esse roteiro de demonstração baseado nos dados que temos nos seus arquivos?**