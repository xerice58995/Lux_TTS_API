import os
import sys

# 🚀 鎖定快取目錄
my_cache_dir = os.path.abspath("./model_weights")
os.environ["HF_HOME"] = my_cache_dir
os.environ["HF_HUB_CACHE"] = my_cache_dir
os.environ["XDG_CACHE_HOME"] = my_cache_dir

import gc
import io
import tempfile
import uuid
from contextlib import asynccontextmanager

import numpy as np
import soundfile as sf
import torch
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTasks

from core import LuxEngine

engine = LuxEngine()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("正在載入 Lux 模型至 GPU...")
    engine.load_model()
    yield
    print("正在關閉 API 並釋放顯存...")
    if engine.model is not None:
        engine.model = None

    gc.collect()

    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()  # 進階清理：清理進程間通訊的顯存


app = FastAPI(lifespan=lifespan)


# -------------------------
# TTS
# -------------------------


@app.post("/tts")
async def tts(
    content_to_synthesize: str = Form(
        ...,
        description="【必填】想要模型說出的文字內容，使用簡體中文以避免發音錯誤。",
        examples=[
            "今天是我第一天上班，对我来说是一个全新的开始，也是一个很重要的学习机会。虽然还在熟悉整个环境與流程，但我會尽快上手，把工作內容做好，也希望在接下来的時間里，能够顺利协助大家的需求。"
        ],
    ),
    speaker_prompt_audio: UploadFile = File(
        ...,
        description="【必填】參考音檔（樣本），15秒左右即可。",
    ),
):

    speaker_audio_path = await save_temp_file(speaker_prompt_audio)

    try:
        wav = engine.generate(
            text=content_to_synthesize,
            prompt_audio=speaker_audio_path,
            num_steps=4,
        )
        return wav_to_file_response(wav, sr=48000)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(speaker_audio_path):
            os.remove(speaker_audio_path)
            print(f"已清理暫存檔: {speaker_audio_path}")


# -------------------------
# 輔助函數
# -------------------------


def wav_to_file_response(wav, sr):
    while isinstance(wav, list) and len(wav) == 1 and (isinstance(wav[0], list) or hasattr(wav[0], "shape")):
        print("DEBUG: 偵測到嵌套結構，正在拆解...")
        wav = wav[0]

    if isinstance(wav, list):
        wav = np.array(wav)
    elif hasattr(wav, "cpu"):
        wav = wav.cpu().numpy()

    wav = wav.astype(np.float32).flatten()

    print(f"DEBUG: 最終音訊採樣數: {len(wav)}")

    # 數據正規化與防爆音
    if np.abs(wav).max() > 0:
        wav = wav / np.abs(wav).max()

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")

    # 寫入實體檔案
    sf.write(
        temp_file.name,
        wav,
        sr if sr else 48000,
        format="WAV",
        subtype="PCM_16",
    )

    # 自動把伺服器端的這個暫存檔消滅
    background_tasks = BackgroundTasks()
    background_tasks.add_task(os.remove, temp_file.name)

    # 3. 回傳標準的檔案下載回應
    return FileResponse(
        path=temp_file.name,
        media_type="audio/wav",
        filename="output.wav",  # 瀏覽器下載時看到的預設檔名
        background=background_tasks,  # 綁定自動清理任務
    )


async def save_temp_file(upload_file: UploadFile):
    ext = os.path.splitext(upload_file.filename)[1]
    tmp_path = f"temp_{uuid.uuid4()}{ext}"
    with open(tmp_path, "wb") as buffer:
        buffer.write(await upload_file.read())
    return tmp_path
