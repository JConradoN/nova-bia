# Base de Conhecimento: GRAHAM-IO

## Dados Utilizados

O **GRAHAM-IO** utiliza uma combinação de arquivos estruturados para fundamentar suas respostas. O agente cruza os dados do perfil do usuário com o catálogo de produtos para garantir que nenhuma recomendação fira o perfil de risco do cliente.

| Arquivo | Formato | Utilização no Agente |
|---------|---------|----------------------|
| `perfil_investidor.json` | JSON | Identifica o perfil (Moderado), metas e reserva de emergência atual. |
| `produtos_financeiros.json` | JSON | Catálogo oficial de ativos (CDB, LCI, Tesouro) com suas respectivas taxas e riscos. |
| `transacoes.csv` | CSV | Analisa o fluxo de caixa para sugerir aportes baseados no saldo disponível. |
| `historico_atendimento.csv` | CSV | Mantém a continuidade de interações passadas, evitando repetições. |

---

## Adaptações e Estratégia de Dados

### Expansão dos Dados
Os dados originais foram mantidos para garantir a integridade do teste, mas o Agente foi instruído a priorizar o campo `objetivo_principal` do arquivo `perfil_investidor.json`. 
* **Exemplo:** Se o objetivo é "Construir reserva de emergência", o agente filtra no `produtos_financeiros.json` apenas itens com `categoria: renda_fixa` e `risco: baixo`.

---

## Estratégia de Integração

### Como os dados são carregados?
O orquestrador em Python utiliza a biblioteca `json` e `pandas` (para os CSVs) para carregar as informações no início da sessão. Os dados são convertidos em strings formatadas que são injetadas no contexto da LLM.

### Contexto Dinâmico (Grounding)
Em vez de enviar todos os dados brutos, o sistema prepara um resumo executivo para a IA:
1. **Identificação:** "O cliente se chama João Silva, perfil moderado."
2. **Saúde Financeira:** "Possui R$ 10.000 em reserva, mas sua meta é R$ 15.000."
3. **Catálogo Relevante:** "Produtos disponíveis para este perfil: [Lista filtrada de produtos_financeiros.json]."

---

## Exemplo de Contexto Montado para a IA

Quando o usuário faz uma pergunta, o **GRAHAM-IO** recebe os dados formatados desta maneira:

```text
DADOS DO CLIENTE (Base de Conhecimento):
- Nome: João Silva
- Perfil: Moderado
- Reserva Atual: R$ 10.000,00 (Meta: R$ 15.000,00)
- Saldo em Conta (Transações): R$ 2.500,00

PRODUTOS DISPONÍVEIS (Filtrados por Risco Baixo/Médio):
1. CDB Liquidez Diária (102% CDI)
2. LCI/LCA (95% CDI - Isento de IR)
3. Tesouro Selic (100% Selic)

INSTRUÇÃO: Com base na margem de segurança de Graham, sugira o fechamento da reserva de emergência.