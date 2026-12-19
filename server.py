import os
from pathlib import Path
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Вердикт ML")

class Question(BaseModel):
    context: str = Field(max_length=1800)
    question: str = Field(min_length=1, max_length=160)

@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "dist/index.html")

@app.post("/mentor")
def mentor(q: Question):
    prompt = "Ты наставник по аналитике. На русском дай короткую наводку по кейсу без итогового ответа. Не отвечай на посторонние темы."
    data = {"model": os.getenv("OLLAMA_MODEL", "qwen2.5:3b"), "stream": False,
            "options": {"num_predict": 240},
            "messages": [{"role":"system","content":prompt},
                         {"role":"user","content":q.context+"\n"+q.question}]}
    try:
        r = httpx.post(os.getenv("OLLAMA_URL","http://127.0.0.1:11434")+"/api/chat",
                       json=data, timeout=60, trust_env=False)
        r.raise_for_status()
        return {"answer": r.json()["message"]["content"]}
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        raise HTTPException(503,"Запустите Ollama и загрузите модель.")
