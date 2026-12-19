import io
import edge_tts
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

app = FastAPI(title="GatoLector TTS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Voces neuronales recomendadas en español
DEFAULT_VOICE = "es-CL-LorenzoNeural"  # Otras: es-CL-CatalinaNeural, es-MX-DaliaNeural, es-MX-JorgeNeural, es-ES-ElviraNeural

class TTSRequest(BaseModel):
    text: str
    voice: str = DEFAULT_VOICE

@app.get("/")
def health():
    return {"ok": True, "service": "GatoLector TTS"}

@app.post("/tts")
async def synthesize(req: TTSRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Texto vacío")

    voice = req.voice.strip() or DEFAULT_VOICE
    try:
        communicate = edge_tts.Communicate(text, voice)
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        audio_bytes = audio_buffer.getvalue()
        if not audio_bytes:
            raise HTTPException(status_code=502, detail="No se recibió audio")
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))