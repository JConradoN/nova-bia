import streamlit as st
import ollama
from faster_whisper import WhisperModel
import edge_tts
import asyncio
import os

# --- CONFIGURAÇÃO DE INTERFACE ---
st.set_page_config(page_title="GRAHAM-IO | On-Premise", page_icon="🏦")

# --- CARREGAMENTO DE MODELOS (Cache) ---
@st.cache_resource
def carregar_whisper():
    # Modelo 'base' é o equilíbrio ideal entre precisão e velocidade no Windows
    return WhisperModel("base", device="cpu", compute_type="int8")

whisper_model = carregar_whisper()

# --- FUNÇÕES CORE ---

async def gerar_voz(texto):
    """Gera áudio usando Edge-TTS (Voz do Antônio)"""
    # Criar pasta data se não existir
    if not os.path.exists("data"):
        os.makedirs("data")
        
    caminho_audio = "data/resposta_graham.mp3"
    comunicador = edge_tts.Communicate(texto, "pt-BR-AntonioNeural")
    await comunicador.save(caminho_audio)
    return caminho_audio

def processar_ia_local(transcricao):
    """Consulta o Ollama com o System Prompt do Graham-IO"""
    try:
        response = ollama.chat(model='llama3.1', messages=[
            {
                'role': 'system', 
                'content': 'Você é o GRAHAM-IO, consultor financeiro do Bradesco/Ágora. Sua voz é proativa. Use o método de Value Investing de Benjamin Graham.'
            },
            {'role': 'user', 'content': transcricao}
        ])
        return response['message']['content']
    except Exception as e:
        return f"Erro ao conectar com o Ollama: {str(e)}"

# --- INTERFACE STREAMLIT ---
st.title("🏦 GRAHAM-IO v0.1.8")
st.markdown("**Status:** 🟢 Local (Soberania de Dados)")

if st.button("🎙️ Processar Áudio (audio_pitch.wav)", use_container_width=True):
    if os.path.exists("audio_pitch.wav"):
        with st.status("Pipeline Local em execução...", expanded=True) as status:
            
            # 1. Escuta (STT)
            st.write("👂 Transcrevendo áudio via Whisper...")
            segments, _ = whisper_model.transcribe("audio_pitch.wav")
            texto_usuario = "".join([s.text for s in segments])
            st.info(f"**Usuário:** {texto_usuario}")
            
            # 2. Raciocínio (LLM)
            st.write("🧠 Consultando Llama 3.1 local...")
            resposta_ia = processar_ia_local(texto_usuario)
            
            # 3. Voz (TTS)
            st.write("🗣️ Sintetizando voz proativa...")
            caminho_voz = asyncio.run(gerar_voz(resposta_ia))
            
            status.update(label="Processamento Concluído!", state="complete")

        # Exibição Final
        st.chat_message("assistant").write(resposta_ia)
        st.audio(caminho_voz, format="audio/mp3", autoplay=True)
        
    else:
        st.error("Arquivo 'audio_pitch.wav' não encontrado na pasta raiz.")

# Rodapé técnico para o Pitch
st.sidebar.markdown("""
### 🏗️ Arquitetura On-Prem
- **LLM:** Ollama / Llama 3.1
- **STT:** Faster-Whisper
- **TTS:** Microsoft Edge (Neural)
- **OS:** Windows (Python 3.13)
""")