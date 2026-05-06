# 🤖 BDD Generator IA

Gerador automático de cenários BDD a partir de vídeos ou áudios utilizando IA.

Este projeto permite transformar uma gravação em texto e, em seguida, gerar cenários no formato **Gherkin (BDD)** com base no conteúdo transcrito — incluindo cenários positivos, negativos e edge cases.

---

## 🚀 Funcionalidades

* 🎤 Upload de vídeo ou áudio (`.mp4`, `.mp3`, `.wav`, `.m4a`)
* 🧠 Transcrição automática com Whisper
* ✏️ Edição manual da transcrição
* ⚙️ Geração de cenários BDD com IA local
* 🎯 Seleção de tipos de cenário:

  * Positivos
  * Negativos
  * Edge cases
* 🧩 Criação de cenários específicos personalizados
* 💾 Exportação automática em `.feature`
* ⬇️ Download direto do arquivo gerado

---

## 🧠 Exemplo de saída

```gherkin
Feature: Login de usuário

Scenario: Login com credenciais válidas
Given que o usuário está na tela de login
When ele informa email e senha válidos
Then ele deve ser autenticado com sucesso

Scenario: Login com senha inválida
Given que o usuário está na tela de login
When ele informa uma senha incorreta
Then o sistema deve exibir uma mensagem de erro

Scenario: Múltiplos cliques no botão de login
Given que o usuário preenche o formulário corretamente
When ele clica várias vezes no botão de login
Then apenas uma requisição deve ser processada
```

---

## 🛠️ Tecnologias utilizadas

* Python
* Streamlit
* Whisper (OpenAI)
* Ollama (LLM local)
* Requests

---

## ⚙️ Como rodar o projeto

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/seu-repo.git
cd seu-repo
```

---

### 2. Crie e ative a venv

```bash
python -m venv venv
```

#### Windows:

```bash
venv\Scripts\activate
```

#### Linux/macOS:

```bash
source venv/bin/activate
```

---

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

---

### 4. Instale e rode o Ollama

Certifique-se de ter o Ollama instalado e rodando localmente.

Baixe um modelo (exemplo):

```bash
ollama pull mistral
```

---

### 5. Execute a aplicação

```bash
streamlit run app.py
```

---

## 📁 Estrutura do projeto

```
.
├── app.py
├── requirements.txt
├── outputs/
├── README.md
└── .gitignore
```

---

## ⚠️ Observações

* O projeto utiliza **modelos locais**, então pode haver variação no tempo de resposta.
* Certifique-se de que o `ffmpeg` está configurado corretamente no sistema.
* O desempenho depende do hardware da máquina.

---

## 💡 Possíveis melhorias futuras

* Seleção de modelo LLM via interface
* Integração com Jira / Azure DevOps
* Geração automática de steps para testes automatizados (Playwright/Cypress)
* Modo “QA avançado” com edge cases mais agressivos
* Suporte a múltiplos cenários organizados por feature

---

## 👩‍💻 Sobre

Projeto desenvolvido com foco em automação de QA e geração inteligente de cenários de teste.
