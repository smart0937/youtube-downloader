# Facebook Reel 下載特異事項

## 視訊編碼
- Facebook Reel 的所有視訊格式皆為 AV1 (av01.0.x)，非 H.264。
- LINE 行動版不支援 MP4 容器內的 AV1 視訊，必須轉碼為 H.264 + yuv420p。

## 格式 ID
- FB Reel 格式 ID 為長數字字串（如 `2356018995215453v`），非 YouTube 風格的簡易 ID（如 `136`）。
- 必須先執行 `yt-dlp --list-formats` 確認可用格式 ID，禁止憑印象猜測。

## 音軌
- FB Reel 通常只有一個 AAC 音軌，`language` 欄位為 `None`。
- 沒有單獨的中文語言標籤可供篩選；使用唯一可用的 AAC 追蹤並以 ffprobe 確認 `codec_name=aac`。

## 轉碼命令
```bash
ffmpeg -y -i <輸入檔> \
  -c:v libx264 -pix_fmt yuv420p -crf 23 \
  -c:a aac -b:a 128k \
  -movflags +faststart \
  <輸出檔>
```
