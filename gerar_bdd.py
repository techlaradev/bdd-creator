import streamlit as st
import whisper
import requests
import tempfile
import os
from datetime import datetime

# ✅ PATH do ffmpeg (PASTA)
os.environ["PATH"] += os.pathsep + r"C:\Users\lara.ayne.c.souza\AppData\Local\Microsoft\WinGet\Links"

# ✅ Diretório de saída
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

st.set_page_config(page_title="BDD Generator IA", layout="centered")

st.title("🤖 Gerador de BDD com IA")
st.write("Upload de vídeo ou áudio → gera cenários BDD automaticamente")

# 🎯 Tipos de cenário
tipos_cenario = st.multiselect(
    "Tipos de cenários:",
    ["Positivos", "Negativos", "Edge cases"],
    default=["Positivos"]
)

# 🎯 Cenários específicos
cenarios_especificos = st.text_area(
    "Cenários específicos (opcional):",
    placeholder="Ex: senha inválida, usuário bloqueado..."
)

# 🔊 Whisper
@st.cache_resource
def load_model():
    return whisper.load_model("base")

model = load_model()

# 🧠 Regras dinâmicas
def montar_regras(tipos, especificos):
    regras = []

    if "Positivos" in tipos:
        regras.append("Inclua cenários positivos")

    if "Negativos" in tipos:
        regras.append("Inclua cenários negativos")

    if "Edge cases" in tipos:
        regras.append("Inclua cenários de borda (edge cases)")

    if especificos.strip():
        regras.append(f"Crie cenários específicos para: {especificos}")
        regras.append("Priorize esses cenários e evite exemplos genéricos")

    return "\n- ".join(regras)

# 🤖 Gerar BDD
def gerar_bdd(texto, tipos, especificos):
    regras_dinamicas = montar_regras(tipos, especificos)

    prompt = f"""
Você é um QA especialista em BDD.

IMPORTANTE:
- NÃO repita o texto original
- NÃO resuma
- SUA RESPOSTA DEVE SER APENAS cenários BDD
- Se não conseguir gerar BDD, diga: "ERRO"

Formato obrigatório:
Feature: ...

Scenario: ...
Given ...
When ...
Then ...

Regras:
- Português
- {regras_dinamicas}

Texto:
\"\"\"{texto}\"\"\"
"""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "mistral",
                "prompt": prompt,
                "stream": False
            },
            timeout=300
        )

        data = response.json()

        if "response" in data:
            return data["response"]
        elif "error" in data:
            return f"❌ Erro do Ollama: {data['error']}"
        else:
            return f"⚠️ Resposta inesperada:\n{data}"

    except requests.exceptions.Timeout:
        return "⏱️ Timeout — modelo demorou muito."

    except Exception as e:
        return f"❌ Erro ao conectar com Ollama: {e}"

# 📤 Upload
uploaded_file = st.file_uploader(
    "Envie um vídeo ou áudio",
    type=["mp4", "mp3", "wav", "m4a"]
)

if uploaded_file:
    st.success("Arquivo enviado!")

    # 💾 salvar temporário
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded_file.read())
        temp_path = tmp.name

    # 🚀 Etapa 1: transcrever
    if st.button("🚀 Gerar transcrição"):
        with st.spinner("🎤 Transcrevendo..."):
            result = model.transcribe(temp_path)
            st.session_state["texto"] = result["text"]

    # 📝 Mostrar e editar transcrição
    if "texto" in st.session_state:
        st.subheader("📝 Texto transcrito")

        texto_editavel = st.text_area(
            "✏️ Edite a transcrição antes de gerar o BDD:",
            value=st.session_state["texto"],
            height=200
        )

        if texto_editavel != st.session_state["texto"]:
            st.info("✏️ Você editou a transcrição — isso melhora a qualidade do BDD!")

        # 🧠 Etapa 2: gerar BDD
        if st.button("🧠 Gerar BDD"):
            with st.spinner("🧠 Gerando BDD..."):
                bdd = gerar_bdd(texto_editavel, tipos_cenario, cenarios_especificos)

            if texto_editavel.strip() == bdd.strip():
                st.error("❌ O modelo apenas repetiu a transcrição.")
            else:
                st.subheader("📄 Resultado")
                st.code(bdd, language="gherkin")

                # 🗂️ Nome arquivo
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"bdd_{timestamp}.feature"
                filepath = os.path.join(OUTPUT_DIR, filename)

                # 💾 Salvar
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(bdd)

                st.success(f"Salvo em: {filepath}")

                # ⬇️ Download
                st.download_button(
                    "⬇️ Baixar arquivo",
                    data=bdd,
                    file_name=filename,
                    mime="text/plain"
                )

    # 🧹 limpar temp
    if os.path.exists(temp_path):
        os.remove(temp_path)