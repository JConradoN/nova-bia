import streamlit as st
import ollama
from faster_whisper import WhisperModel
import edge_tts
import asyncio
import os
import json

# --- CONFIGURAÇÃO DE CAMINHOS ---
# Usando o caminho que você forneceu no log do terminal
BASE_DIR = r"C:\Users\morph\OneDrive\Documentos\Python\DIO\NOVA-BIA"
DATA_DIR = os.path.join(BASE_DIR, "data")
PROMPT_FILE = os.path.join(BASE_DIR, "system_prompt.txt")

st.set_page_config(page_title="GRAHAM-IO | Portal do Consultor", page_icon="🏦", layout="wide")

# --- FUNÇÃO PARA CARREGAR CLIENTES DAS SUBPASTAS ---
def carregar_base_clientes():
    clientes = {}
    if os.path.exists(DATA_DIR):
        # Percorre as subpastas em /data/ (carlos_heitor, joao_silva, etc.)
        for pasta_cliente in os.listdir(DATA_DIR):
            caminho_completo = os.path.join(DATA_DIR, pasta_cliente)
            
            if os.path.isdir(caminho_completo):
                arquivo_perfil = os.path.join(caminho_completo, "perfil_investidor.json")
                
                if os.path.exists(arquivo_perfil):
                    with open(arquivo_perfil, "r", encoding="utf-8") as f:
                        dados = json.load(f)
                        # Identifica o cliente pelo nome no JSON ou nome da pasta
                        nome_key = dados.get("nome", pasta_cliente.replace("_", " ").title())
                        clientes[nome_key] = dados
    return clientes

# --- CARREGAR CATÁLOGO GERAL ---
def carregar_catalogo():
    caminho_cat = os.path.join(DATA_DIR, "produtos_financeiros.json")
    if os.path.exists(caminho_cat):
        with open(caminho_cat, "r", encoding="utf-8") as f:
            return json.dumps(json.load(f), ensure_ascii=False)
    return "[]"

# --- INICIALIZAÇÃO DE MODELOS ---
@st.cache_resource
def load_whisper():
    return WhisperModel("base", device="cpu", compute_type="int8")

whisper_model = load_whisper()

# --- INTERFACE ---
st.title("🏦 GRAHAM-IO: Consultoria Patrimonial Ágora")

clientes_db = carregar_base_clientes()
catalogo_geral = carregar_catalogo()

with st.sidebar:
    st.header("👤 Seleção de Cliente")
    if clientes_db:
        nome_selecionado = st.selectbox("Escolha o Investidor:", list(clientes_db.keys()))
        cliente = clientes_db[nome_selecionado]
        
        # Dashboard do Perfil
        st.divider()
        st.metric("Saldo em Conta", f"R$ {cliente.get('saldo', 0):,.2f}")
        st.info(f"**Perfil:** {cliente.get('perfil', 'Não definido')}")
        st.caption(f"**Objetivo:** {cliente.get('objetivo', 'Geral')}")
    else:
        st.error("Pasta 'data' não encontrada ou sem perfis JSON.")
        st.stop()
    
    st.divider()
    modo_voz = st.toggle("Resposta por Voz (Antônio)", value=True)

# --- LOGICA DE CHAT ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Exibe histórico
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# --- PROCESSAMENTO ---
def responder(texto_usuario):
    # Carrega o system_prompt.txt e injeta os dados do cliente selecionado
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        template = f.read()
    
    prompt_sistema = template.format(
        saldo=cliente.get("saldo", 0),
        nome=nome_selecionado,
        objetivo=cliente.get("objetivo", "investir"),
        perfil=cliente.get("perfil", "Moderado"),
        produtos_json=catalogo_geral
    )

    response = ollama.chat(model='llama3.1', messages=[
        {'role': 'system', 'content': prompt_sistema},
        *st.session_state.messages,
        {'role': 'user', 'content': texto_usuario}
    ])
    return response['message']['content']

# Entradas
prompt_final = None
chat_input = st.chat_input("Digite sua dúvida financeira...")

if st.button("🎙️ Processar Áudio (audio_pitch.wav)"):
    audio_path = os.path.join(BASE_DIR, "audio_pitch.wav")
    if os.path.exists(audio_path):
        with st.spinner("Transcrevendo..."):
            segments, _ = whisper_model.transcribe(audio_path)
            prompt_final = "".join([s.text for s in segments])
    else:
        st.error("Arquivo audio_pitch.wav não encontrado na pasta raiz.")

entrada_final = chat_input or prompt_final

if entrada_final:
    st.session_state.messages.append({"role": "user", "content": entrada_final})
    with st.chat_message("user"): st.markdown(entrada_final)
    
    with st.chat_message("assistant"):
        with st.spinner("Graham-IO analisando..."):
            resposta = responder(entrada_final)
            st.markdown(resposta)
            
            if modo_voz:
                out_audio = os.path.join(DATA_DIR, "output.mp3")
                asyncio.run(edge_tts.Communicate(resposta, "pt-BR-AntonioNeural").save(out_audio))
                st.audio(out_audio, format="audio/mp3", autoplay=True)
                
    st.session_state.messages.append({"role": "assistant", "content": resposta})