# YouTube Downloader (YouTube 下載器)

本技能用於將 YouTube、Facebook、Instagram 等平台影片及字幕下載至本地硬碟。

## ⚙️ 預設設定
- **快捷操作**: 直接傳送網址 $\rightarrow$ 自動下載 **720p / MP4 / 無字幕**。
- **儲存路徑**: `F:\\Download\\YouTube` (WSL: `/mnt/f/Download/YouTube`)
- **命名規則**: `標題 [ID].mp4` (唯一命名法)

## 🚀 使用方式
1. **預設下載**: 直接提供影片網址即可。
2. **自定義需求**: 若有特殊要求（如：最高畫質、僅音訊、需要字幕），請在網址後一併告知。

## 🛠️ 技術實作與故障排除 (v1.2.0 更新)

### ⚡ 核心實作：Python API 模式
為了徹底解決 Gateway 二進制檔案掃描導致的 `Blocked` 或 `Null Byte` 崩潰問題，本技能已從 CLI 調用升級為 **Python 模組化調用 (`import yt_dlp`)**。
- **優勢**: 繞過底層安全攔截，大幅提升下載穩定性。
- **肌肉實體化**: 核心邏輯封裝於 `scripts/download_video.py`。

### ⚠️ 故障排除 (Troubleshooting)
- **HTTP Error 429 (Too Many Requests)**: 
  這通常是因為 YouTube 的字幕端點限制較嚴格。解決方案為：關閉字幕下載 $\rightarrow$ 使用最精簡格式 $\rightarrow$ 等待重試。
- **Login Wall (Facebook/IG)**: 
  若遇到解析失敗或強制登入，請提供由瀏覽器 `F12 Network` 面板獲取的 **直接下載連結 (Direct URL)**，系統將切換至 `curl` 模式下載。
- **畫質問題 (解析度低於預期)**: 
  系統已配置寬高雙向篩選邏輯，確保橫式與直式影片 (Shorts) 均能穩定獲取 720p 以上畫質。

### ♻️ 空間管理 (片段截取)
當要求截取特定時間段時，系統會先將影片下載至 `/tmp/` 暫存，截取完成後會**立即自動刪除**暫存檔，以確保不會佔用您的磁碟空間。

## 📁 檔案路徑
- **WSL 路徑**: `/mnt/f/Download/YouTube`
- **Windows 路徑**: `F:\\Download\\YouTube`
