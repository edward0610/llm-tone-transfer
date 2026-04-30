# 基於 LLM 的可控語氣轉換

- 這個專案旨在實現大型語言模型（LLM）的語氣轉換與評分系統。
- 作者：葉毅慧、卓湧恩

## 主要目標

- 建立一個語氣轉換系統。它有自己的個性，回覆更有趣。
- 驗證參考資料和prompt對語氣生成的影響。設計對照實驗，比較模型在只有prompt和加上資料集的表現差異。
- 比較多種模型在語氣轉換的表現。出哪種方法表現最好。

## 目錄結構

```text
llm-tone-transfer/
├── src/                     # 原始程式碼與資料處理
│   └── data/                # 測試資料與 JSONL 資料集
├── scorer/                  # 評分模組，負責語氣等級判分
│   ├── model_clients.py     # 模型客戶端封裝
│   ├── README.md            # scorer 專屬說明文件
│   ├── requirements.txt     # scorer 專屬依賴清單
│   ├── scorer_prompt.py     # 評分 prompt 定義
│   └── scorer.py            # 評分主體邏輯
├── generator/               # 生成模組，負責語氣轉換任務
│   ├── main.py              # 生成流程主程式
│   ├── generator.py         # 各模型生成器定義
│   ├── change.py            # 同等級換句話說/同義改寫
│   ├── prompts.py           # prompt 建立器
│   ├── scorer.py            # local scorer wrapper
│   └── utils.py             # 共享工具與環境初始化
├── results/                 # 生成與評分結果檔案（輸出資料）
├── .env                     # 環境變數設定（自行設定）
├── requirements.txt        # 專案依賴套件清單
└── README.md                # 專案說明文件
```

## 等級定義
| 等級 | 名稱  | 定義 | 關鍵字/範例 |
| :--- | :--- | :--- | :--- |
| **1** | **溫和 Polite / Warm**| 語氣柔軟，以維護關係或展現禮貌為目的。 | 謝謝、麻煩你、喔、吧、不好意思 |
| **2** | **中性 Neutral / Factual** | 如機器人或新聞報導般陳述事實，不帶個人情緒。 | 僅傳遞資訊，無語助詞 |
| **3** | **不滿 Direct Anger** | 情緒直接外露，直球對決。表達憤怒、指責或命令。 | 閉嘴、你很煩、爛透了、抱怨 |
| **4** | **酸 Sarcastic** | 陰陽怪氣、高級反諷。用誇獎形式貶低，帶有幽默感。 | 你的智商真是人類奇蹟、挖苦 |

## 資料集
| 檔案名稱 | 格式 | 筆數 | 說明 |
| :--- | :--- | :--- | :--- |
| **dataset.jsonl** | `{"text", "score"}` | 641 | 完整資料集 |
| **dataset_scorer.jsonl** | `{"text", "score"}` | 452 |  提供給Scorer作為 Few-shot 範例 |
| **dataset_test.jsonl** | `{"text", "score"}` | 189 |  紀錄測試句的「原始語氣」，作為改寫任務的來源輸入。 |
| **dataset_test_generator.jsonl** | `{"text", "target"}` | 567 | 由 `dataset_test.jsonl` 擴展而來，指定原句需改寫成的目標語氣。 |
### 資料切分說明
```text
[dataset.jsonl](641筆) ───────> [dataset_scorer.jsonl] (452筆)
                   └───> [dataset_test.jsonl]   (189筆)
```

## 資料集範例  

| 等級  | 名稱 | 範例 |
| :---: | :----- | :--- | 
| **1** | **溫和** | 請多指教，很高興認識你。 |
| **2** | **中性** | 我們還是照原本的計畫進行吧。 | 
| **3** | **不滿** | 你這樣做只會讓大家更討厭你而已。 |
| **4** | **酸** | 我小時候被狗咬過，所以現在看你有點害怕。 |

## 模型介紹
- `scorer`：語氣裁判系統。負責評分，高準確率。
詳細內容請參考 [`scorer/README.md`](scorer/README.md)。
- `generator`：負責生成改寫句子和變更語氣。詳細內容請參考 [`generator/README.md`](generator/README.md)。


## 執行方式

1. 先安裝依賴：

```bash
pip install -r requirements.txt
```

2. 建立 `.env` 檔，並填入必要的 API key，例如：

```text
GOOGLE_API_KEY=你的_google_api_key
HUGGINGFACE_TOKEN=你的_huggingface_token
GROQ_API_KEY=你的_qroq_api_key
OPENAI_API_KEY=你的_openai_api_key
```
## 執行主程式

```bash
cd generator
python main.py
```

**說明**:
- 用 3 個模型對每句進行語氣轉換
- 用 2 種 prompt 類型 (Basic/Data)
- **Data 類型會自動從 `dataset_test.jsonl` 載入每個等級前30句作為 few-shot 範例**
- 自動評分並保存結果

**輸出**:
- 結果保存到 `results/generator/` 目錄下的 CSV 檔案
- 每個模型 + few-shot 配置都有對應的結果資料

**說明**: 
現在只有一種 few-shot 配置 (30x4)，即每個等級前 30 句作為範例

---

## 常見問題

**Q: 執行時出現「找不到 dataset_test.jsonl」?**
A: 確認 `src/data/dataset_test.jsonl` 檔案存在，路徑應相對於專案根目錄。

**Q: API 金鑰錯誤?**
A: 檢查 `.env` 檔案是否正確設定，金鑰是否有效。

**Q: 如何修改每個等級 few-shot 的句子數量?**
A: 在 `generator/generator.py` 中找到 `DataPromptBuilder1()` 並修改 `sample_size` 參數，例如 `DataPromptBuilder1(sample_size=50)`。

## 現有結果比較
### scorer

| 模型名稱 | 準確率 (Accuracy) |
| :--- | :---: |
| **gpt-4o-mini** | **93.41%** |
| Breeze-7B-Instruct-v1_0 | 50.00% |
| Meta-Llama-3-8B-Instruct | 45.83% |

### generator
老師的程式碼:
| 系列 | zero-shot | 4-shot | 8-shot | 12-shot |
|---|---|---|---|---|
| `Llama-3.1-8B-Instruct` | 43.56% | 29.98% | 27.51% | 26.63% |
| `Llama-Breeze2-8B-Instruct` | 25.40% | 30.86% | 34.92% | 36.16% |

簡報上的（我不知道是哪個檔案的結果）:
| 系列 | zero-shot | 4-shot | 8-shot | 12-shot |
|---|---|---|---|---|
| `Llama-3.1-8B-Instruct` | 58.77% | 29.98% | 29.95% | 28.07% |
| `Llama-Breeze2-8B-Instruct` | 35.09% | 36.84% | 38.60% | 40.35% |
