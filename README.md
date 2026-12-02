# AIR DJ 隔空手勢智慧 DJ 控制台

AIR DJ 是以手勢與超音波距離控制音樂的互動作品。

- **電腦鏡頭**：辨識手勢 0、1、2、3、5。
- **AMB82-MINI + HC-SR04**：量測手與感測器距離，透過 USB Serial 傳送資料。
- **瀏覽器控制台**：播放本機 MP3、顯示鏡頭畫面、距離、手勢、模式與音樂狀態。

> 本版本採用電腦鏡頭進行手勢辨識。AMB82-MINI 只負責超音波距離資料，這是目前最穩定、可展示的 MVP 架構。

## 成果連結

- GitHub repository：請建立後填入你的網址
- YouTube 展示影片：請上傳 2–3 分鐘作品展示後填入網址
- 報告：[`docs/AIR_DJ_實作報告.pdf`](docs/AIR_DJ_實作報告.pdf) 與可編輯 Word 檔

## 硬體

| HC-SR04 | AMB82-MINI | 說明 |
|---|---:|---|
| VCC | 5 V | 模組供電 |
| GND | GND | 必須共地 |
| TRIG | Arduino Pin 2 / PF7 | 觸發脈波 |
| ECHO | Arduino Pin 1 / PF6 | **中間必須加 5 V → 3.3 V 分壓或 level shifter** |

**安全警告：**HC-SR04 的 ECHO 為 5 V，不能直接連到 AMB82 的 3.3 V GPIO；務必先加分壓器或邏輯位準轉換器。

## 專案結構

```text
AIR_DJ_GitHub/
├─ firmware/
│  └─ AIR_DJ_AMB82_HCSR04/
│     └─ AIR_DJ_AMB82_HCSR04.ino  # AMB82 距離韌體
├─ dashboard/
│  ├─ index.html                  # AIR DJ 網頁控制台
│  └─ serve.py                    # 本機網頁伺服器
├─ docs/                           # PDF 與 Word 報告
├─ air_dj_core.py                  # 控制邏輯範例
├─ demo.py                         # 控制邏輯模擬
└─ test_core.py                    # 控制邏輯單元測試
```

## 操作步驟

### 1. 上傳 AMB82 韌體

1. 使用 Arduino IDE 開啟 `firmware/AIR_DJ_AMB82_HCSR04/AIR_DJ_AMB82_HCSR04.ino`。
2. 選擇板子 **AMB82-MINI** 與正確 COM port。
3. 上傳後，以 115200 baud 開啟 Serial Monitor。
4. 正常時會持續顯示：

```text
AIR_DJ_DISTANCE_READY
DIST_CM:29.1
```

5. 確認輸出正常後，關閉 Serial Monitor，讓 Chrome 使用 COM port。

### 2. 啟動網頁控制台

在 `dashboard` 資料夾執行：

```powershell
python serve.py
```

以 Chrome 開啟：

```text
http://127.0.0.1:8080
```

按「啟動電腦鏡頭」並允許 Chrome 使用鏡頭，再按「連接 COM3」（若你的序列埠不是 COM3，Chrome 會讓你選擇正確的 AMB82 序列埠）。

### 3. 載入音樂與控制

在控制台選擇本機 MP3 檔案後，使用下列手勢：

| 手勢 | 功能 | 距離控制 |
|---|---|---|
| 0 | 握拳，或拇指與食指圈成 O：開始／恢復播放 | 無 |
| 5 | 五指張開：暫停 | 無 |
| 1 | 食指：音量模式 | 距離映射為 0–100% |
| 2 | 食指＋中指：歌曲進度模式 | 0–30 cm → 0–100%；15 cm = 50% |
| 3 | 食指＋中指＋無名指：切歌模式 | <10 cm 上一首；10–15 cm 不動作；>15 cm 下一首 |

## 測試

不需要額外 Python 套件即可驗證核心邏輯：

```powershell
python -m unittest -v test_core.py
python demo.py
```

展示前請依序確認：

1. Serial Monitor 持續顯示 `DIST_CM:<數字>`。
2. 網頁距離卡與手移動同步。
3. 電腦鏡頭畫面中綠色手部關鍵點會跟著手移動。
4. 選取 MP3 後，依序測試播放、暫停、音量、即時進度與切歌。

## AI 使用與驗證

本專案曾使用 ChatGPT／Codex 協助系統規劃、程式開發與除錯。AI 產生內容均以實機驗證：Arduino Serial Monitor 確認距離資料、Chrome Web Serial 確認 COM port 資料、鏡頭預覽確認手部關鍵點，以及播放器實測確認音樂控制。

## 上傳 GitHub

```powershell
git add .
git commit -m "Initial AIR DJ project"
git branch -M main
git remote add origin https://github.com/你的帳號/AIR-DJ.git
git push -u origin main
```

請先在 GitHub 建立一個空白 repository，且建立時不要勾選 README、.gitignore 或 license，避免第一次推送產生衝突。
