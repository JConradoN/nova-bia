import streamlit as st
import ollama
from faster_whisper import WhisperModel
import edge_tts
import asyncio
import os
import json
import pandas as pd

# --- CONFIGURAÇÃO DE CAMINHOS ---
BASE_DIR = r"C:\Users\morph\OneDrive\Documentos\Python\DIO\NOVA-BIA"
DATA_DIR = os.path.join(BASE_DIR, "data")
PROMPT_FILE = os.path.join(BASE_DIR, "system_prompt.txt")

st.set_page_config(page_title="GRAHAM-IO | Portal Bradesco", layout="wide")

# --- FUNÇÃO PARA CALCULAR SALDO E CARREGAR PERFIL ---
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
                
                # Cálculo do Saldo via CSV (Transações)
                saldo_calculado = 0.0
                if os.path.exists(trans_path):
                    df = pd.read_csv(trans_path)
                    # Soma entradas e subtrai saídas
                    entradas = df[df['tipo'] == 'entrada']['valor'].sum()
                    saidas = df[df['tipo'] == 'saida']['valor'].sum()
                    saldo_calculado = entradas - saidas
                
                nome_cliente = perfil.get("nome", pasta.replace("_", " ").title())
                clientes[nome_cliente] = {
                    "perfil": perfil.get("perfil_investidor", "Não Definido"),
                    "objetivo": perfil.get("objetivo_principal", "Investir"),
                    "saldo": saldo_calculado,
                    "pasta": pasta
                }
    return clientes

# --- INICIALIZAÇÃO ---
clientes_db = carregar_dados_completos()

with st.sidebar:
    st.header("👤 Área do Consultor")
    if clientes_db:
        nome_sel = st.selectbox("Selecione o Cliente:", list(clientes_db.keys()))
        c = clientes_db[nome_sel]
        
        # Dashboard com os dados reais dos arquivos que você mandou
        st.divider()
        st.metric("Saldo Calculado (CSV)", f"R$ {c['saldo']:,.2f}")
        st.info(f"**Perfil:** {c['perfil']}")
        st.caption(f"**Objetivo:** {c['objetivo']}")
    else:
        st.error("Nenhum dado encontrado em /data")
        st.stop()

# --- LÓGICA DO PROMPT (Preenchendo as chaves do seu arquivo txt) ---
def responder_ia(msg_usuario, dados_cliente):
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        template = f.read()
    
    # Carrega catálogo geral (ajuste o caminho se necessário)
    catalogo_path = os.path.join(DATA_DIR, "produtos_financeiros.json")
    produtos = "[]"
    if os.path.exists(catalogo_path):
        with open(catalogo_path, "r", encoding="utf-8") as f:
            produtos = f.read()

    # Preenche o template exatamente como o seu arquivo txt pede
    prompt_sistema = template.format(
        saldo=dados_cliente['saldo'],
        nome=nome_sel,
        objetivo=dados_cliente['objetivo'],
        perfil=dados_cliente['perfil'],
        produtos_json=produtos
    )

    res = ollama.chat(model='llama3.1', messages=[
        {'role': 'system', 'content': prompt_sistema},
        {'role': 'user', 'content': msg_usuario}
    ])
    return res['message']['content']

# --- INTERFACE DE CHAT ---
st.title(f"🏦 Atendimento: {nome_sel}")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for m in st.session_state.chat_history:
    with st.chat_message(m["role"]): st.write(m["content"])

user_input = st.chat_input("Dúvida sobre o patrimônio...")

# Botão de voz (usando seu arquivo fixo)
if st.button("🎙️ Analisar Áudio"):
    audio_file = os.path.join(BASE_DIR, "audio_pitch.wav")
    if os.path.exists(audio_file):
        whisper = WhisperModel("base", device="cpu", compute_type="int8")
        seg, _ = whisper.transcribe(audio_file)
        user_input = "".join([s.text for s in seg])
    else:
        st.error("Arquivo audio_pitch.wav não encontrado.")

if user_input:
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    with st.chat_message("user"): st.write(user_input)
    
    with st.chat_message("assistant"):
        resposta = responder_ia(user_input, c)
        st.write(resposta)
        
        # TTS via Edge-TTS
        out_audio = os.path.join(DATA_DIR, "output.mp3")
        asyncio.run(edge_tts.Communicate(resposta, "pt-BR-AntonioNeural").save(out_audio))
        st.audio(out_audio, format="audio/mp3", autoplay=True)
        
    st.session_state.chat_history.append({"role": "assistant", "content": resposta})