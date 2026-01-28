# Sioyek LLM Assistant

An AI-powered Q&A extension for [Sioyek](https://sioyek.info/). It allows you to ask questions about your current PDF page and get answers from **Google Gemini** (Cloud/Fast) or **Ollama** (Local/Private).

## Features
- **Context-Aware:** Sends the text of the current, previous, and next pages to the AI.
- **Dual Provider:** Supports Google Gemini 2.0 Flash (Default) or Local LLMs via Ollama.
- **Fast UI:** Native popup dialogs for questions and answers.

## Installation

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    (Ensure you have `python-tk` installed on your system).

2.  **Copy Files:**
    Place `ask_llm.py` and `llm_config.json` in your Sioyek scripts directory (e.g., `~/.config/sioyek/scripts/`).

3.  **Get an API Key (For Gemini):**
    - Get a free key from [Google AI Studio](https://aistudio.google.com/app/apikey).
    - Create a file named `gemini_api_key.txt` in your scripts directory.
    - Paste the key inside.

4.  **Configure Sioyek:**
    Add to `prefs_user.config`:
    ```config
    new_command _ask /path/to/python /path/to/scripts/ask_llm.py "%{file_path}" "%{page_number}"
    ```

    Add to `keys_user.config`:
    ```config
    _ask A
    ```

## Configuration
Edit `llm_config.json` to change settings:

```json
{
    "provider": "gemini", 
    "ollama_model": "phi3",
    "ollama_url": "http://localhost:11434/api/generate",
    "context_radius": 1
}
```
- Change `provider` to `"ollama"` to use local models.
- Increase `context_radius` to feed more pages to the AI.
