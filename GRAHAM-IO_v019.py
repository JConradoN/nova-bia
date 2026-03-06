import streamlit as st
import ollama
from faster_whisper import WhisperModel
import edge_tts
import asyncio
import os
import json

# --- CONFIGURAÇÃO ---
st.set_page_config(page_title="GRAHAM-IO | Bradesco", page_icon="🏦", layout="wide")

# --- CARREGAR SYSTEM PROMPT DO ARQUIVO ---
def carregar_prompt_oficial():
    try:
        with open("system_prompt.txt", "r", encoding="utf-8") as f:
            content = f.read()
        
        # Simulando dados do cliente para preencher o template do arquivo
        return content.format(
            saldo=15420.50, 
            nome="Investidor", 
            objetivo="Aposentadoria", 
            perfil="Moderado",
            produtos_json=json.dumps(["CDB Pós-Fixado", "Tesouro IPCA", "LCI Ágora"])
        )
    except Exception as e:
        st.error(f"Erro ao carregar system_prompt.txt: {e}")
        return "Você é o GRAHAM-IO, consultor financeiro."

PROMPT_CONFIGURADO = carregar_prompt_oficial()

# --- MODELOS ---
@st.cache_resource
def init_models():
    return WhisperModel("base", device="cpu", compute_type="int8")

whisper_model = init_models()

# --- FUNÇÕES ---
async def gerar_audio(texto):
    if not os.path.exists("data"): os.makedirs("data")
    path = "data/output.mp3"
    # Antônio é a voz oficial para o mentor sereno
    await edge_tts.Communicate(texto, "pt-BR-AntonioNeural").save(path)
    return path

# --- INTERFACE ---
st.title("🏦 GRAHAM-IO v0.2.1")
st.sidebar.markdown("### 🛠️ Configuração On-Prem")
modo_voz = st.sidebar.toggle("Ativar Voz Proativa", value=True)

if st.button("🎙️ Processar Entrada de Voz (audio_pitch.wav)", use_container_width=True):
    if os.path.exists("audio_pitch.wav"):
        with st.status("Graham-IO analisando...") as s:
            # 1. Escuta
            seg, _ = whisper_model.transcribe("audio_pitch.wav")
            user_text = "".join([s.text for s in seg])
            st.chat_message("user").write(user_text)
            
            # 2. Pensa (Com as regras do system_prompt.txt)
            resp = ollama.chat(model='llama3.1', messages=[
                {'role': 'system', 'content': PROMPT_CONFIGURADO},
                {'role': 'user', 'content': user_text}
            ])
            resposta_ia = resp['message']['content']
            
            # 3. Fala
            if modo_voz:
                audio_path = asyncio.run(gerar_audio(resposta_ia))
            
            s.update(label="Análise concluída!", state="complete")

        st.chat_message("assistant").write(resposta_ia)
        if modo_voz:
            st.audio(audio_path, format="audio/mp3", autoplay=True)
    else:
        st.error("Arquivo audio_pitch.wav não encontrado.")