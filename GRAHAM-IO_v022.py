import streamlit as st
import ollama
from faster_whisper import WhisperModel
import edge_tts
import asyncio
import os
import json
import pandas as pd
from streamlit_mic_recorder import mic_recorder  # Nova biblioteca para microfone

# --- CONFIGURAÇÃO DE CAMINHOS ---
BASE_DIR = r"C:\Users\morph\OneDrive\Documentos\Python\DIO\NOVA-BIA"
DATA_DIR = os.path.join(BASE_DIR, "data")
PROMPT_FILE = os.path.join(BASE_DIR, "system_prompt.txt")

st.set_page_config(page_title="GRAHAM-IO | Live Voice", layout="wide")

# --- LÓGICA DE DADOS (CARREGAR CLIENTES) ---
@st.cache_data
def carregar_dados_completos():
    clientes = {}
    if not os.path.exists(DATA_DIR): return clientes
    for pasta in os.listdir(DATA_DIR):
        caminho_pasta = os.path.join(DATA_DIR, pasta)
        if os.path.isdir(caminho_pasta):
            perfil_path = os.path.join(caminho_pasta, "perfil_investidor.json")
            trans_path = os.path.join(caminho_pasta, "transacoes.csv")
            if os.path.exists(perfil_path):
                with open(perfil_path, "r", encoding="utf-8") as f:
                    perfil = json.load(f)
                saldo_calculado = 0.0
                if os.path.exists(trans_path):
                    df = pd.read_csv(trans_path)
                    saldo_calculado = df[df['tipo'] == 'entrada']['valor'].sum() - df[df['tipo'] == 'saida']['valor'].sum()
                nome_cliente = perfil.get("nome", pasta.replace("_", " ").title())
                clientes[nome_cliente] = {
                    "perfil": perfil.get("perfil_investidor", "Não Definido"),
                    "objetivo": perfil.get("objetivo_principal", "Investir"),
                    "saldo": saldo_calculado
                }
    return clientes

@st.cache_resource
def load_whisper():
    return WhisperModel("base", device="cpu", compute_type="int8")

whisper_model = load_whisper()
clientes_db = carregar_dados_completos()

# --- SIDEBAR ---
with st.sidebar:
    st.header("👤 Dashboard do Consultor")
    nome_sel = st.selectbox("Cliente Ativo:", list(clientes_db.keys()))
    c = clientes_db[nome_sel]
    st.metric("Saldo Real", f"R$ {c['saldo']:,.2f}")
    st.info(f"**Perfil:** {c['perfil']}\n\n**Objetivo:** {c['objetivo']}")
    st.divider()
    modo_voz = st.toggle("Resposta por Voz", value=True)

# --- INTERFACE DE CHAT ---
st.title(f"🏦 Atendimento Graham-IO: {nome_sel}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.write(m["content"])

# --- CAPTURA DE ÁUDIO DO MICROFONE ---
st.write("### 🎙️ Fale com o Graham-IO")
audio_capturado = mic_recorder(
    start_prompt="Clique para Falar",
    stop_prompt="Parar Gravação",
    just_once=True,
    key='recorder'
)

user_input = st.chat_input("Ou digite aqui...")

# Processamento do Áudio capturado
if audio_capturado:
    with st.spinner("Transcrevendo sua voz..."):
        # Salva o buffer de áudio temporariamente
        with open("temp_audio.wav", "wb") as f:
            f.write(audio_capturado['bytes'])
        
        segments, _ = whisper_model.transcribe("temp_audio.wav")
        user_input = "".join([s.text for s in segments])

# --- RESPOSTA DA IA ---
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"): st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Analisando patrimônio..."):
            # Carrega Prompt e Catálogo
            with open(PROMPT_FILE, "r", encoding="utf-8") as f: template = f.read()
            cat_path = os.path.join(DATA_DIR, "produtos_financeiros.json")
            with open(cat_path, "r", encoding="utf-8") as f: produtos = f.read()

            prompt_sistema = template.format(
                saldo=c['saldo'], nome=nome_sel, 
                objetivo=c['objetivo'], perfil=c['perfil'], 
                produtos_json=produtos
            )

            res = ollama.chat(model='llama3.1', messages=[
                {'role': 'system', 'content': prompt_sistema},
                *st.session_state.messages
            ])
            resposta = res['message']['content']
            st.write(resposta)

            if modo_voz:
                out_path = os.path.join(DATA_DIR, "output.mp3")
                asyncio.run(edge_tts.Communicate(resposta, "pt-BR-AntonioNeural").save(out_path))
                st.audio(out_path, format="audio/mp3", autoplay=True)

    st.session_state.messages.append({"role": "assistant", "content": resposta})