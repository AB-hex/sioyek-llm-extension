import sys
import os
import requests
import fitz  # pymupdf
import tkinter as tk
from tkinter import simpledialog, scrolledtext, messagebox
from datetime import datetime
from google import genai
import json

# Configuration
DEBUG_LOG_FILE = os.path.expanduser("~/.config/sioyek/scripts/llm_debug.log")
GEMINI_KEY_FILE = os.path.expanduser("~/.config/sioyek/scripts/gemini_api_key.txt")
CONFIG_FILE = os.path.expanduser("~/.config/sioyek/scripts/llm_config.json")

def log(msg):
    with open(DEBUG_LOG_FILE, "a") as f:
        f.write(f"[{datetime.now()}] {msg}\n")

def load_config():
    defaults = {
        "provider": "gemini",
        "ollama_model": "phi3",
        "ollama_url": "http://localhost:11434/api/generate",
        "context_radius": 1
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                user_config = json.load(f)
                defaults.update(user_config)
        except Exception as e:
            log(f"Error loading config: {e}")
    return defaults

def get_gemini_key():
    if not os.path.exists(GEMINI_KEY_FILE):
        return None
    try:
        with open(GEMINI_KEY_FILE, "r") as f:
            return f.read().strip()
    except Exception as e:
        log(f"Error reading key file: {e}")
        return None

def get_context(file_path, page_num, radius=1):
    """Extracts text from the current page and surrounding pages."""
    log(f"Extracting context from: {file_path} around page {page_num} (Radius: {radius})")
    try:
        doc = fitz.open(file_path)
        start_p = max(0, page_num - radius)
        end_p = min(len(doc), page_num + radius + 1)
        
        context = ""
        for p in range(start_p, end_p):
            context += f"--- Page {p+1} ---\n"
            context += doc[p].get_text()
            context += "\n"
        log(f"Extracted {len(context)} characters of context.")
        return context
    except Exception as e:
        log(f"Error extracting context: {e}")
        return f"Error extracting text: {e}"

def ask_ollama(prompt, context, config):
    """Sends the context and question to Ollama (Local)."""
    full_prompt = f"Context from the document:\n{context}\n\nQuestion: {prompt}\n\nAnswer concisely based on the context provided:"
    url = config.get("ollama_url")
    model = config.get("ollama_model")
    
    log(f"Sending request to Ollama ({url} - {model})...")
    
    try:
        response = requests.post(url, json={
            "model": model,
            "prompt": full_prompt,
            "stream": False
        })
        if response.status_code == 200:
            log("Ollama responded successfully.")
            return response.json().get("response", "No response from model.")
        else:
            log(f"Ollama error: {response.status_code} - {response.text}")
            return f"Error: {response.status_code} - {response.text}"
            
    except Exception as e:
        log(f"Connection error to Ollama: {e}")
        return f"Error connecting to Ollama: {e}"

def ask_gemini(api_key, prompt, context):
    """Sends the context and question to Gemini (Cloud) using the new google.genai SDK."""
    log("Initializing Gemini Client (New SDK)...")
    try:
        client = genai.Client(api_key=api_key)
        
        full_prompt = f"""
        You are a helpful reading assistant. 
        Context from the document:
        {context}
        
        Question: {prompt}
        
        Answer concisely based on the context provided.
        """
        
        log("Sending request to Gemini (gemini-2.0-flash)...")
        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=full_prompt
        )
        log("Gemini responded successfully.")
        return response.text
    except Exception as e:
        log(f"Gemini API error: {e}")
        return f"Error connecting to Gemini: {e}"

def show_answer_window(root, provider, question, answer):
    """Displays the answer in a window using the existing root."""
    log("Showing answer window.")
    
    root.deiconify() 
    root.title(f"AI Answer ({provider})")
    root.geometry("600x500")
    
    for widget in root.winfo_children():
        widget.destroy()
    
    lbl = tk.Label(root, text=f"Q: {question}", font=("Arial", 12, "bold"), pady=10, anchor="w")
    lbl.pack(fill='x', padx=10)
    
    txt = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 11))
    txt.pack(expand=True, fill='both', padx=10, pady=10)
    
    txt.insert(tk.END, answer)
    txt.config(state=tk.DISABLED) 
    
    btn = tk.Button(root, text="Close (Esc)", command=root.destroy)
    btn.pack(pady=5)
    
    root.bind('<Escape>', lambda e: root.destroy())
    root.mainloop()

def main():
    log("Script started (New SDK).")
    config = load_config()
    provider = config.get("provider", "gemini")
    
    if len(sys.argv) < 2:
        log("Usage error: missing args.")
        print("Usage: python ask_llm.py [file_path] [page_num]")
        return

    file_path = sys.argv[1].strip('"')
    try:
        page_num = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    except:
        page_num = 0

    log(f"File: {file_path}, Page: {page_num}, Provider: {provider}")

    api_key = get_gemini_key()
    
    if provider == "gemini" and not api_key:
        log("Gemini selected but no key found. Falling back to Ollama.")
        provider = "ollama"

    try:
        root = tk.Tk()
        root.withdraw()
        
        question = simpledialog.askstring(f"Sioyek AI ({provider})", "Ask a question about this page:", parent=root)
        
        if question:
            log(f"User asked: {question}")
            context = get_context(file_path, page_num, radius=config.get("context_radius", 1))
            
            if provider == "ollama":
                answer = ask_ollama(question, context, config)
            else:
                answer = ask_gemini(api_key, question, context)
            
            show_answer_window(root, provider, question, answer)
        else:
            log("User cancelled.")
            root.destroy()
            
    except Exception as e:
        log(f"CRITICAL ERROR: {e}")
        import traceback
        log(traceback.format_exc())

if __name__ == "__main__":
    main()
