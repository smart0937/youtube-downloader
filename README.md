# YouTube Downloader (YouTube 下載器)

本技能用於將 YouTube、Facebook、Instagram 等平台影片及字幕下載至本地硬碟，並支援 LINE 相容格式轉碼與中文音軌確認。

---

## ⚙️ 預設設定

| 項目 | 預設值 |
|------|--------|
| **快捷操作** | 直接傳送網址 → 自動下載 **720p / MP4 / 無字幕** |
| **解析度** | `720p` (Shorts 直向影片同樣 720×1280) |
| **儲存路徑** | `F:\Download\YouTube` (WSL: `/mnt/f/Download/YouTube`) |
| **命名規則** | `標題 [ID].mp4` (唯一命名法，防止同名覆蓋) |
| **字幕設定** | 快捷模式：不下載；標準模式：下載中文字幕 (.srt) |

---

## 🚀 使用方式

1. **預設下載**：直接提供影片網址，系統自動下載 720p MP4 無字幕版本。
2. **指定語音軌**：如需中文發音，請在請求中註明「中文音軌」或「中文發音」。系統會先執行 `yt-dlp --list-formats` 確認目標語言標籤（如 `[zh-Hant]`），再選擇正確的格式 ID 下載。
3. **LINE 相容格式**：所有下載後的影片皆會轉碼為 H.264 + AAC + yuv420p + fast-start，確保 LINE 行動版可正常播放。
4. **檔案超連結**：下載完成後提供可直接在 Windows 檔案總管開啟的 `file:///` 超連結。

---

## 🛠️ 技術實作 (v1.3.0)

### 核心實作：Python API 模式

為了徹底解決 Gateway 二進制檔案掃描導致的 `Blocked` 或 `Null Byte` 崩潰問題，本技能使用 **Python 模組化調用 (`import yt_dlp`)** 取代直接呼叫 CLI 二進制檔。

- **腳本位置**: `scripts/download_video.py`
- **環境依賴**: `pip install yt-dlp`

### 📋 執行流程

1. **解析請求**：確認 URL、解析度、路徑、字幕需求、**語言需求**（如「中文發音」）。
2. **準備環境**：`mkdir -p [OUTPUT_PATH]`。
3. **列出格式並確認音軌語言**：若用戶有語言要求，先執行 `yt-dlp --list-formats <url>`，篩選出目標語言（如 `[zh-Hant]`）對應的格式 ID，**禁止憑印象猜編號**。
4. **模組化下載**：使用 `execute_code` 調用 `yt_dlp.YoutubeDL`，明確指定確認過的視訊與音訊格式 ID。
5. **驗證音軌**：下載後用 `ffprobe` 檢查音軌的 `language` 欄位是否符合要求；若不符，刪除並重新下載正確格式。
6. **後處理**：若需轉碼或翻譯，執行對應的 `ffmpeg` 流程。
7. **交付**：通知最終檔案路徑並提供 Windows 檔案總管超連結。

### ⏱️ 長視頻區間截取 (Segment Extraction from Long Videos)

針對長視頻（如 YouTube 直播、長片），不需要下載整個檔案，只需截取指定時間區間即可。

#### 步驟 1：獲取直接串流 URL（不下載整檔）

使用 `yt_dlp.YoutubeDL` 設定 `download=False`，取得視訊與音訊的直接串流 URL。

```python
import yt_dlp

yurl = 'https://youtu.be/3Pcorb3CoPo'
ydl_opts = {'quiet': True, 'no_warnings': True}
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(yurl, download=False)

video_url = None
audio_url = None
for f in info.get('formats', []):
    if f.get('vcodec') != 'none' and f.get('height') == 720 and video_url is None:
        video_url = f.get('url')
    if f.get('acodec') != 'none' and audio_url is None:
        audio_url = f.get('url')
```

#### 步驟 2：立即使用直鏈（過期快）

YouTube 的 `googlevideo.com` 直鏈包含 `expire` 時間，獲取後必須立刻用 `ffmpeg`，不能久置。若音訊直鏈回 `403 Forbidden`，改用 `yt_dlp` 帶 HTTP headers 下載音訊檔案（`yt_dlp` 自帶適當 headers/cookies）。

#### 步驟 3：ffmpeg 截取片段（`-ss` 必須放在 `-i` 之前）

`-ss` 參數必須放在 `-i` 之前才能正確 seek，放在之後會導致輸出為空（0 bytes）：

```bash
ffmpeg -y \
  -ss <start_seconds> -i <video_url> \
  -ss <start_seconds> -i <audio_file> \
  -t <duration_seconds> \
  -c:v libx264 -pix_fmt yuv420p -crf 23 \
  -c:a aac -b:a 128k \
  -movflags +faststart \
  <output_FILE>
```

| 位置 | 結果 |
|------|------|
| `-ss` 放在 `-i` 之前 | 快速 seek，輸出正確 |
| `-ss` 放在 `-i` 之後 | 導致輸出為空（0 bytes），錯誤 |

- `-t` 指定輸出時長（結束時間 − 開始時間）。

#### 步驟 4：清理中間檔案

轉碼完成後刪除下載的音訊中間檔，只保留 `*_LINE.mp4` 最終檔案。

---

## 🔇 多語言音軌確認（防鳥）

若用戶要求特定語言發音（如「中文音軌」），**禁止憑格式編號猜測**，必須執行以下確認流程：

1. **下載前先列出所有格式**：執行 `yt-dlp --list-formats <url>`，列出所有可用的音軌格式。
2. **篩選目標語言**：在輸出中尋找包含目標語言標籤（如 `[zh-Hant]`、`[zh-Hans]`、`[en-US]`）的音軌格式 ID。
3. **明確指定格式 ID**：下載時直接使用確認過的格式 ID（例如 `140-2` 對應 `[zh-Hant] Chinese (Traditional) original medium`），而非使用 `bestaudio` 或模糊的格式編號。
4. **下載後用 ffprobe 驗證**：執行 `ffprobe -select_streams a:0 -show_entries stream=language,title <file>`，確認實際音軌的 `language` 欄位符合用戶要求（如 `zho`、`chi`、`zh-Hant`）。
5. **若發現不符**：刪除錯誤檔案，重新以正確格式 ID 下載。

---

## 📱 LINE 相容視訊轉碼

LINE 行動版不支援 MP4 容器內的 AV1 視訊或 Opus 音訊。若下載後的檔案無法在 LINE 播放，需轉碼為 LINE 相容格式。

### 轉碼命令 (ffmpeg)

```bash
ffmpeg -y -i <輸入檔> \
  -c:v libx264 -pix_fmt yuv420p -crf 23 \
  -c:a aac -b:a 128k \
  -movflags +faststart \
  <輸出檔>
```

| 參數 | 說明 |
|------|------|
| `-c:v libx264` | H.264 視訊編碼 (LINE 相容) |
| `-pix_fmt yuv420p` | 像素格式 (必要，否則某些播放器無法顯示) |
| `-crf 23` | 視訊品質 (預設，可調整) |
| `-c:a aac -b:a 128k` | AAC 音訊編碼 (LINE 相容，取代 Opus) |
| `-movflags +faststart` | 將 moov atom 移至檔案開頭，支援行動端快速啟動 |

---

## 📎 交付：Windows 檔案總管超連結 (file:///)

下載完成後，需提供能直接打開檔案所在目錄的 Windows 檔案總管超連結。

- **資料夾連結**: `file:///F:/Download/YouTube/`
- **直接開啟檔案**: `file:///F:/Download/YouTube/<檔名>`

### 路徑編碼規則

Windows `file:///` URL 中的特殊字元必須 percent-encode，否則連結無效：

| 字元 | 編碼 |
|------|------|
| `#` | `%23` |
| `[` | `%5B` |
| `]` | `%5D` |
| 空格 | `%20` |
| `&` | `%26` |

**範例**: `/mnt/f/Download/YouTube/沒有反應#搞笑短片#funny [SREbJH_Zoqg].mp4`  → `file:///F:/Download/YouTube/沒有反應%23搞笑短片%23funny%20%5BSREbJH_Zoqg%5D.mp4`

---

## ⚠️ 故障排除

| 問題 | 解決方案 |
|------|----------|
| **HTTP 429 (Too Many Requests)** | 移除字幕請求 → 簡化格式 → 等待重試 |
| **Login Wall (Facebook/IG)** | 請提供由瀏覽器 F12 Network 面板獲取的 **Direct URL**，系統切換至 `curl` 下載 |
| **Gateway Blocked/Crash** | 絕對禁止調用 `~/.local/bin/yt-dlp` 二進制檔，必須使用 `import yt_dlp` 模組化調用 |
| **畫質低於預期** | 系統已配置寬高雙向篩選邏輯，確保橫式與直式影片 (Shorts) 均能穩定獲取 720p 以上畫質 |
| **音軌語言錯誤** | 依「多語言音軌確認」流程，重新以正確 `[zh-Hant]` 格式 ID 下載 |
| **音訊直鏈 403 Forbidden** | 改用 `yt_dlp` 帶 HTTP headers 下載音訊檔案（`import yt_dlp` 模組化調用） |

---

## 📁 檔案路徑

| 環境 | 路徑 |
|------|------|
| **WSL 路徑** | `/mnt/f/Download/YouTube` |
| **Windows 路徑** | `F:\Download\YouTube` |

---

## 📂 技能目錄結構

```
youtube-downloader/
├── SKILL.md              (技能主說明，英文/繁體中文混合)
├── README.md             (本文件，中文使用說明)
├── scripts/
│   └── download_video.py (核心下載腳本)
├── references/
│   └── youtube-shorts-resolution.md (Shorts 解析度參考)
└── .git/                 (Git 版本控制)
---

*版本：1.3.0 | 最後更新：2026-12-18 | 語言：繁體中文*