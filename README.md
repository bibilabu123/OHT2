# OHT 派工排程工具

這個專案目前以 `oht_scheduler.html` 為主要使用介面：匯入或輸入任務資料，設定 OHT 數量與派工規則，並直接在網頁中呈現排程結果與績效比較。

## HTML 單頁版

直接用瀏覽器開啟：

```text
oht_scheduler.html
```

HTML 版支援：

- 匯入 Excel、CSV 或 JSON 任務資料
- 直接貼上 CSV 文字匯入任務資料
- 左側資料來源以分頁切換照片、檔案、貼上資料
- 從網頁直接下載 Excel 匯入範本
- 上傳表格照片並以瀏覽器端 OCR 辨識
- OCR 前圖片強化，提高表格照片辨識率
- 人工新增、刪除、修改任務資料
- 將目前輸入的任務資料保存在瀏覽器中
- 下次開啟自動載入已保存資料
- 下載目前任務資料為 CSV 備份
- 設定 OHT 數量
- 勾選 EDD、SPT、FCFS、LPT
- 每個派工規則旁有 `i` 說明，可查看該規則的運算邏輯
- 直接在網頁中呈現績效比較、比較表與各規則排程結果
- 自動產生績效比較總結，推薦目前資料下表現較佳的派工規則
- 顯示績效指標計算公式
- 匯出排程結果、績效比較與計算公式到 Excel
- 以圖示化 OHT 任務路徑圖呈現每台 OHT 的任務順序

HTML 版使用 CDN 載入 Tesseract.js 與 SheetJS。第一次執行 OCR 或匯入 Excel 時需要網路。

## OCR 建議

OCR 很受照片品質影響，建議：

- 盡量正上方拍攝，避免斜角
- 表格文字要清楚、不要太小
- 避免陰影、反光、皺摺
- 使用白底黑字或高對比表格
- 若 OCR 結果仍不穩，優先使用 Excel 範本匯入

## 匯入資料格式

Excel 或 CSV 第一列需包含欄位名稱：

- 任務
- LOT
- 可開始時間
- 搬運時間
- 需求到達時間

範例：

```csv
任務,LOT,可開始時間,搬運時間,需求到達時間
T1,L001,0,12,30
T2,L002,0,8,20
```

JSON 可使用物件陣列：

```json
[
  {
    "任務": "T1",
    "LOT": "L001",
    "可開始時間": 0,
    "搬運時間": 12,
    "需求到達時間": 30
  }
]
```

時間欄位目前使用數值時間，例如 `0`、`15`、`30`，可代表分鐘或其他統一時間單位。

## 保存資料

按「保存資料」會將目前表格保存在瀏覽器的 localStorage。之後用同一個瀏覽器開啟同一個 HTML 檔案，會自動載入保存資料。

「清空任務」只清空目前畫面，不會刪除保存資料；若要刪除保存資料，請按「清除保存」。

## 派工規則

- `EDD`: 需求到達時間最早者優先
- `SPT`: 搬運時間最短者優先
- `FCFS`: 可開始時間最早者優先
- `LPT`: 搬運時間最長者優先

## Python 版備用

專案仍保留原本的 Python 版檔案，若需要離線批次處理或輸出檔案，可使用以下方式。

### 安裝

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

另外需安裝 Tesseract OCR 主程式，並確認系統可執行 `tesseract`。

Windows 可參考 UB Mannheim Tesseract installer，安裝繁體中文語言包時請包含 `chi_tra`。

### 設定

請修改 `main.py` 的設定區：

```python
image_path = "input/photo.jpg"
oht_count = 3
rules = ["EDD", "SPT", "FCFS", "LPT"]
output_path = "output/oht_schedule_result.xlsx"
manual_csv_path = ""
```

如果 OCR 結果需要人工修正，程式會輸出 `output/ocr_review.csv`。修正後可設定：

```python
manual_csv_path = "output/ocr_review.csv"
```

再重新執行排程。

### 執行

```bash
cd oht_scheduler
python main.py
```

若要先用範例資料測試，不走 OCR，可在 `main.py` 設定：

```python
manual_csv_path = "sample_tasks.csv"
```
