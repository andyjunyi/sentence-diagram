# 專案規則：英文五大基本句型

## 語音檔一律用 edge-tts 產生

- 網頁上所有的英文語音（句子、詞塊、單字，一般速度與慢速）都必須是用 **edge-tts** 產生的 mp3，放在 `audio/`。
- 不要手錄、不要用其他 TTS 服務，也不要依賴瀏覽器內建語音（`speechSynthesis` 只是找不到檔案時的備援，正常情況不該被用到）。
- 產生方式：在專案資料夾執行 `python tools/gen_audio.py`
  - 只會補還沒有的檔案；`--force` 全部重做；`--voice` 換聲音（預設 `en-US-JennyNeural`）。
  - 同時更新 `audio/manifest.js`（檔案清單與每個字的時間點，詞塊隨朗讀亮起要靠它）。
  - 需要網路；依賴 `pip install edge-tts`。
- 新增或修改任何英文句子後，一定要重新執行 `tools/gen_audio.py`，確認每個有播放按鈕的句子都有 mp3。
  - 腳本會自動讀取 `index.html` 內的句子資料、測驗題庫和 `sent:'...'` 例句。
  - 資料裡沒有現成整句的句子（例如圖解入門只留主幹的句子）要手動加進 `tools/gen_audio.py` 的 `INTRO_SKELETON`。
- 檔名規則：`slug(句子)`（小寫、非英數字換成 `_`），慢速版加 `_slow`；`gen_audio.py` 的 `slug()` 要和 `index.html` 的 `slugOf()` 保持一致。

## 同一頁有兩個例句：一女一男

- 第一個例句用女聲（`en-US-JennyNeural`），第二個例句（資料裡的 `ex2`）用男聲（`en-US-GuyNeural`，`--male-voice` 可換）。
- 男聲音檔的檔名加 `m_` 前綴（例如 `m_he_sleeps_on_the_sofa.mp3`），因為同一個句子在別頁可能是第一個例句，要用女聲。
- 網頁端：`playBtn(text, true)` 會在按鈕加 `data-voice="m"`，`speak(..., male)` 會改抓 `m_` 檔。新頁面若有第二個例句，記得傳 `true`。
