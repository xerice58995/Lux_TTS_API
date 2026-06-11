
## 快速啟動 Lux-tts

1. 使用Docker建立環境:
   ```bash
   docker build -t lux_api .
   ```

2. 啟動 API:
    ```bash
    docker run --rm --gpus all -d \
        -p 10007:8000 \
        -v /伺服器路徑/model_weights:/app/model_weights \
        --name lux_test \
        lux_api
    ```

3. 測試API:
    啟動後請訪問：http://<伺服器網址>:10007/docs 進入 Swagger UI 進行測試，或是使用curl呼叫。
    ```curl
    curl -X POST "http://localhost:10007/tts" \
      -F 'speaker_prompt_audio=@./Sample.wav' \
      -F 'content_to_synthesize=今天是我第一天上班，对我来说是一个全新的开始，也是一个很重要的学习机会。虽然还在熟悉整个环境与流程，但我会尽快上手，把工作内容做好，也希望在接下来的时间里，能够顺利协助大家的需求。' \
      --output output.wav
    ```

4. 關閉 API:
    ```bash
    docker stop lux_test 
    docker rm lux_test
    ```

## 使用說明

### API規格

API端點```/tts```已根據公司要求將參數做以下設置：
```
    - content_to_synthesize: 要合成的文字內容
    - speaker_prompt_audio: 參考音檔
    - speaker_prompt_text_transcription: 參考音檔的文字稿
```

curl 命令方式：
  ```curl
  curl -X POST "http://localhost:10007/tts" \
    -F 'speaker_prompt_audio=@./Sample.wav' \
    -F 'content_to_synthesize=今天是我第一天上班，对我来说是一个全新的开始，也是一个很重要的学习机会。虽然还在熟悉整个环境与流程，但我会尽快上手，把工作内容做好，也希望在接下来的时间里，能够顺利协助大家的需求。' \
    --output output.wav
  ```

--------------------------------------------------------------------------------
### 模型說明：
Lux-TTS為極輕量化TTS模型，可於GPU上達到RTF:0.03 (快於realtime十倍以上速度)，即便是在CPU上也能達到RTF:0.56 (快於realtime兩倍速度)。

其他:
Lux-TTS原始Repo [Github](https://github.com/ysharma3501/LuxTTS)
