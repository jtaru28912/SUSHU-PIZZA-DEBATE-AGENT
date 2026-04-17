---
title: AutoGen Agent ChatBot
emoji: 🤖
colorFrom: blue
colorTo: orange
sdk: docker
app_port: 7860
license: mit
---

# AutoGen Agent ChatBot

A simple Streamlit app that runs a playful debate between:

- Pizza Lover
- Sushi Lover
- Judge Agent

The project is intentionally small, but it is now organized for cleaner maintenance and easier deployment.

## Project Structure

```text
.
|-- app.py
|-- main.py
|-- src/
|   |-- agents.py
|   |-- config.py
|   |-- logger.py
|   |-- state.py
|   `-- ui.py
|-- .streamlit/
|   `-- config.toml
|-- requirements.txt
|-- Dockerfile
|-- .env.example
`-- hf_deploy.ps1
```

## Local Run

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

2. Create a local `.env` from `.env.example` and set:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

3. Start the app:

```bash
streamlit run app.py
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Hugging Face Spaces Deployment

This repository is prepared for a Docker-based Hugging Face Space.

### Recommended setup

- Space SDK: `Docker`
- App port: `7860`
- Secret: `OPENAI_API_KEY`

### Hugging Face Secrets

Add this in your Space settings:

- `OPENAI_API_KEY`

The app automatically uses the secret from the environment. Local `.env` loading is only used for local development.

### One-file deployment helper

Use [hf_deploy.ps1](</e:/AUTOGEN AI AGENT/hf_deploy.ps1>) for a PowerShell-based flow that:

- logs in with the `hf` CLI
- creates a new Docker Space
- uploads this project to the Space
- prints the resulting Space URL

## Notes

- The core app behavior is still the same pizza-vs-sushi debate.
- The latest pass adds logging, stronger exception handling, better prompts, and a cleaner UI.
