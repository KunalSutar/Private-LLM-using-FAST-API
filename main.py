from fastapi import FastAPI
from pydantic import BaseModel
import ollama
from pyngrok import ngrok
import uvicorn
import threading

app = FastAPI()

# Start ngrok tunnel
public_url = ngrok.connect(8000)
print(f"Public URL: {public_url}")

# Store sessions in memory
sessions = {}

class PromptInput(BaseModel):
    prompt: str
    session_id: str

@app.post("/generate")
def generate(data: PromptInput):
    session_id = data.session_id

    # Initialize session if not exists
    if session_id not in sessions:
        sessions[session_id] = []

    # Add user message
    sessions[session_id].append({"role": "user", "content": data.prompt})

    # Send conversation so far to Ollama
    response = ollama.chat(
        model="deepseek-r1",
        messages=sessions[session_id]
    )

    # Add assistant reply to session
    sessions[session_id].append(response["message"])

    return {"response": response["message"]["content"]}

# Start FastAPI server in a thread
def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8000)

if __name__ == "__main__":
    threading.Thread(target=run_server).start()
