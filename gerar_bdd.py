import streamlit as st
import requests
import tempfile
import os
from datetime import datetime

# ✅ CONFIG STREAMLIT (PRECISA SER PRIMEIRO)
st.set_page_config(page_title="BDD Generator IA", layout="centered")

# ✅ PATH do ffmpeg (se usar whisper)
os.environ["PATH"] += os.pathsep + r"C:\Users\lara.ayne.c.souza\AppData\Local\Microsoft\WinGet\Links"

# ✅ Diretório de saída
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# 🔥 PRELOAD OLLAMA
# =========================
@st.cache_resource
def preload_ollama(model="mistral:7b-instruct"):
    try:
        requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": "", "keep_alive": "1h", "stream": False},
            timeout=(10, 120)
        )
        return True
    except Exception:
        return False

preload_ok = preload_ollama()

if not preload_ok:
    st.warning("⚠️ Não consegui pré-carregar o modelo (seguindo assim mesmo).")

# =========================
# 🎨 HEADER
# =========================
st.title("🤖 Gerador de BDD com IA")
st.write("Gere cenários BDD automaticamente a partir de texto, áudio ou Playwright")

# =========================
# 🎯 TIPOS DE CENÁRIO
# =========================
tipos_cenario = st.multiselect(
    "Tipos de cenários:",
    ["Positivos", "Negativos", "Edge cases"],
    default=["Positivos"]
)

# ✅ NOVO TOGGLE OUTLINE
usar_outline = st.checkbox("🧪 Usar Scenario Outline", value=False)

cenarios_especificos = st.text_area(
    "Cenários específicos (opcional):",
    placeholder="Ex: senha inválida, usuário bloqueado..."
)

# =========================
# 🧠 REGRAS DINÂMICAS
# =========================
def montar_regras(tipos, especificos):
    regras = []

    if "Positivos" in tipos:
        regras.append("Inclua cenários positivos")

    if "Negativos" in tipos:
        regras.append("Inclua cenários negativos")

    if "Edge cases" in tipos:
        regras.append("Inclua cenários de borda")

    if especificos.strip():
        regras.append(f"Cenários específicos: {especificos}")

    return "\n- ".join(regras)

# =========================
# 🤖 GERAR BDD
# =========================
def gerar_bdd(conteudo, tipos, especificos, usar_outline, origem="texto"):

    regras = montar_regras(tipos, especificos)

    if origem == "playwright":
        contexto = "A entrada é um script Playwright."
    else:
        contexto = "A entrada é um texto descritivo."

    # ✅ DEFINE FORMATO DINÂMICO
    if usar_outline:
        formato = """
Formato obrigatório:
- Use Scenario Outline
- Inclua Examples com pelo menos 3 variações

Feature: ...

Scenario Outline: ...
Given ...
When ...
Then ...

Examples:
| campo | valor |
"""
    else:
        formato = """
Formato obrigatório:
Feature: ...

Scenario: ...
Given ...
When ...
Then ...
"""

    prompt = f"""
Você é um QA especialista em BDD.

IMPORTANTE:
- Gere APENAS Gherkin válido
- NÃO explique nada
- NÃO invente texto fora do padrão

{formato}

Regras obrigatórias:

- Nunca use "Scenario: Background"
- Sempre use "Background:" quando houver passos comuns

- Background deve conter:
  - Setup compartilhado
  - Navegação inicial
  - Pré-condições

- Se múltiplos cenários começam com os mesmos passos:
  → mover esses passos para Background

- Não repetir passos do Background dentro dos cenários

- Cenários devem conter apenas variações de comportamento

- Use corretamente:
  - Background
  - Scenario
  - Scenario Outline (quando aplicável)

- Se houver dados variáveis:
  → usar Scenario Outline + Examples

Regras adicionais:
- Português
- {regras}

Contexto:
{contexto}

Entrada:
\"\"\"{conteudo}\"\"\"
"""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "mistral:7b-instruct",
                "prompt": prompt,
                "keep_alive": "30m",
                "stream": False,
                "options": {
                    "num_predict": 700,
                    "temperature": 0.2
                }
            },
            timeout=(10, 900)
        )

        response.raise_for_status()
        data = response.json()

        return data.get("response", "⚠️ Resposta inesperada")

    except Exception as e:
        return f"❌ Erro: {e}"

# =========================
# 💾 HELPERS
# =========================
def salvar_e_download(texto):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome = f"bdd_{timestamp}.feature"
    caminho = os.path.join(OUTPUT_DIR, nome)

    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto)

    st.success(f"Salvo em: {caminho}")

    st.download_button("⬇️ Baixar", texto, nome)

# =========================
# ✏️ EDITOR + GERAÇÃO
# =========================
def editor(origem):
    if "conteudo" not in st.session_state:
        st.info("Adicione conteúdo primeiro")
        return

    texto = st.text_area("✏️ Edite o conteúdo:", st.session_state["conteudo"])

    if st.button("🧠 Gerar BDD"):
        with st.spinner("Gerando..."):
            bdd = gerar_bdd(texto, tipos_cenario, cenarios_especificos, usar_outline, origem)

        st.code(bdd, language="gherkin")
        salvar_e_download(bdd)

# =========================
# 📥 MODOS DE INPUT
# =========================
modo = st.radio(
    "Entrada:",
    ["Texto", "Arquivo .txt", "Playwright (.py)"]
)

if modo == "Texto":
    texto = st.text_area("Cole o conteúdo")
    if texto:
        st.session_state["conteudo"] = texto
    editor("texto")

elif modo == "Arquivo .txt":
    file = st.file_uploader("Envie .txt", type=["txt"])
    if file:
        st.session_state["conteudo"] = file.read().decode("utf-8")
    editor("texto")

else:
    file = st.file_uploader("Envie script Playwright", type=["py"])
    if file:
        st.session_state["conteudo"] = file.read().decode("utf-8")
    editor("playwright")
