import streamlit as st
import ollama
from faster_whisper import WhisperModel
import edge_tts
import asyncio
import os
import json
import pandas as pd
from streamlit_mic_recorder import mic_recorder

# --- CONFIGURAÇÃO DE CAMINHOS ---
BASE_DIR = r"C:\Users\morph\OneDrive\Documentos\Python\DIO\NOVA-BIA"
DATA_DIR = os.path.join(BASE_DIR, "data")
PROMPT_FILE = os.path.join(BASE_DIR, "system_prompt.txt")

st.set_page_config(page_title="GRAHAM-IO | Pro", layout="wide")

# --- CARREGAMENTO DE MODELOS (Agora com Small e Barra de Progresso) ---
@st.cache_resource
def load_whisper():
    with st.spinner("Carregando Cérebro Auditivo (Whisper Small)..."):
        # O modelo 'small' tem ~480MB, o download acontece apenas na primeira vez
        return WhisperModel("small", device="cpu", compute_type="int8")

whisper_model = load_whisper()

# --- FUNÇÕES DE DADOS (JSON + CSV) ---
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
                saldo = 0.0
                if os.path.exists(trans_path):
                    df = pd.read_csv(trans_path)
                    saldo = df[df['tipo'] == 'entrada']['valor'].sum() - df[df['tipo'] == 'saida']['valor'].sum()
                nome_cliente = perfil.get("nome", pasta)
                clientes[nome_cliente] = {
                    "perfil": perfil.get("perfil_investidor", "Moderado"),
                    "objetivo": perfil.get("objetivo_principal", "Investir"),
                    "saldo": saldo
                }
    return clientes

clientes_db = carregar_dados_completos()

# --- SIDEBAR DASHBOARD ---
with st.sidebar:
    st.header("🏦 Bradesco Assets")
    nome_sel = st.selectbox("Cliente:", list(clientes_db.keys()))
    c = clientes_db[nome_sel]
    st.metric("Saldo Real", f"R$ {c['saldo']:,.2f}")
    st.info(f"**Perfil:** {c['perfil']}\n\n**Objetivo:** {c['objetivo']}")
    st.divider()
    modo_voz = st.toggle("Resposta por Voz", value=True)

# --- CHAT INTERFACE ---
st.title(f"Consultoria Graham-IO: {nome_sel}")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.write(m["content"])

# --- MICROFONE COM ALTA PRECISÃO ---
st.write("### 🎙️ Fale com seu Consultor")
audio_capturado = mic_recorder(
    start_prompt="🔴 Iniciar Conversa",
    stop_prompt="⏹️ Finalizar e Enviar",
    just_once=True,
    key='recorder'
)

# --- PROCESSAMENTO DO ÁUDIO (MÁXIMA PRECISÃO PT-BR) ---
user_input = st.chat_input("Ou digite sua dúvida...")

if audio_capturado:
    with st.status("Graham-IO está ouvindo com atenção...", expanded=False) as status:
        audio_path = "temp_audio.wav"
        with open(audio_path, "wb") as f:
            f.write(audio_capturado['bytes'])
        
        # Parâmetros de alta precisão para PT-BR
        segments, info = whisper_model.transcribe(
            audio_path,
            language="pt",
            beam_size=5,
            initial_prompt="Olá Graham-IO, vamos falar sobre investimentos, Bradesco, Ágora, saldo, CDB e ações.",
            vad_filter=True # Remove silêncios para não "alucinar" palavras
        )
        
        user_input = "".join([s.text for s in segments])
        status.update(label="Voz reconhecida com sucesso!", state="complete")

# --- RESPOSTA Llama 3.1 ---
if user_input and user_input.strip() != "":
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"): st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Analisando sua carteira..."):
            # Prompting
            with open(PROMPT_FILE, "r", encoding="utf-8") as f: template = f.read()
            # Catálogo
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