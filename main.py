from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from telethon import TelegramClient, events
import os

app = FastAPI()

# ❗ API details environment variables se lo (safe)
api_id = int(os.getenv("39977451"))
api_hash = os.getenv("152813622f85748931086060dc35d43e")

client = TelegramClient("session", api_id, api_hash)

files_db = []

@app.on_event("startup")
async def start():
    try:
        await client.connect()
        print("Server started (no login)")
    except Exception as e:
        print("Error:", e)

# Upload
@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    msg = await client.send_file("me", data)

    return {
        "id": msg.id,
        "name": file.filename
    }

# Files
@app.get("/files")
async def files():
    return files_db

# Stream
@app.get("/stream/{id}")
async def stream(id: int):
    msg = await client.get_messages("me", ids=id)
    file = await msg.download_media()
    return FileResponse(file)

# Listener (only saved messages)
@client.on(events.NewMessage(outgoing=True))
async def handler(event):
    me = await client.get_me()

    # only saved messages filter
    if event.chat_id == me.id and event.message.file:
        file_data = {
            "id": event.message.id,
            "name": event.message.file.name or "file"
        }
        files_db.append(file_data)

        print("New file detected:", file_data)
