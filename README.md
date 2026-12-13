# doc2md-toolkit

## 什麼時候需要安裝？

若助手能直接讀取一份教材，且抽查標題、內文與頁碼相符，就能接著備課。口述主題、讀取純文字或製作網頁也可直接進行。需要本機批次轉檔、保留可搜尋的文字稿，或直排中文被拆成逐字換行時，再用本工具。掃描影像仍需獨立辨識與核對。

第 1 次到第 3 次社群都在 Codex 開啟「我的教學網頁」。把有權使用的原始檔與轉出的文字放在「教材」，保留最上層的「教學筆記.txt」，不要將原始教材放入 site。

0.3.0 版開始預設保留既有檔案。若發現同名輸出，整批會在轉檔前停止。請用 `-o` 分別指定不同檔名，例如 `doc2md "教材/習作.docx" -o "教材/習作-文字版.md"`。可用 `doc2md --version` 核對版本。

一個整合教材友善 `pdf2txt` 與一般文件用 MarkItDown 的文件轉 Markdown / Text 工具包。

目標是讓使用者只記一個指令：

```powershell
doc2md "檔案.pdf"
```

## Codex skill

這個 repo 也可以作為 Codex skill 使用。當老師或使用者需要把 PDF、Word、PowerPoint、教師手冊或教材檔轉成 AI 容易處理的 Markdown / Text 時，可以請 Codex 安裝並使用這個 GitHub 專案。

給 Codex 的建議說法：

```text
請從這個 GitHub 專案安裝並使用 doc2md-toolkit，協助我把教材文件轉成 Markdown 或 UTF-8 文字，再用轉換後的內容建立教學成果：

https://github.com/chianwu-hash/doc2md-toolkit
```

## 工具分工

| 情境 | 建議引擎 |
| --- | --- |
| 檔名可辨識的中文教材、備課用書、課本 PDF，或指定直行文字 PDF | `pdf2txt` |
| `.docx`、`.pptx`、`.xlsx`、`.xls`、HTML、CSV、JSON、XML、EPUB、一般非教材 PDF | `markitdown` |
| 10 頁以內的掃描 PDF、圖片型文件、沒有文字層的 PDF | 可先轉成逐頁圖片，再用小量 OCR 或 AI 視覺讀取救援 |
| 超過 10 頁的掃描 PDF、圖片型文件、複雜表格、公式、多欄版面 | 不在本工具主流程內，請先標記為需要正式 OCR 或人工確認 |

`auto` 會依檔名中的教材線索選擇 PDF 引擎；若檔名不明確，請加 `--engine pdf2txt`。整份 PDF 無文字層會回報錯誤，部分頁面無文字層則會在輸出中標記待檢查。舊版 `.doc`、`.ppt` 不支援直接轉換，請先轉成 `.docx`、`.pptx`。

教材 PDF 的預設 SOP：

1. 先用 `pdf2txt` 轉成 `.md`，作為正式文字來源。
2. 檢查標題、段落、表格、頁碼、頁首頁尾與是否漏頁。
3. 若是 10 頁以內的掃描檔、圖片型文件或沒有文字層，可轉成逐頁圖片後，用小量 OCR 或 AI 視覺讀取救援。
4. 若超過 10 頁，或版面包含複雜表格、公式、多欄內容，請標記為需要正式 OCR 或人工確認。
5. 不建議把 MarkItDown 當中文教材 PDF 的主流程；它較適合 Office 與一般文件。

## 安裝

輕量版：

```powershell
pip install -e .
```

常見 Office / PDF 格式所需的 MarkItDown 依賴：

```powershell
pip install -e ".[all]"
```

## 使用

自動判斷：

```powershell
doc2md "example.pdf"
```

指定輸出：

```powershell
doc2md "example.docx" -o "example.md"
```

資料夾批次轉換：

```powershell
doc2md "D:\in\documents" -o "D:\out\md"
```

遞迴處理資料夾：

```powershell
doc2md "D:\in\documents" -o "D:\out\md" --recursive
```

指定引擎：

```powershell
doc2md "一般文件.docx" --engine markitdown
doc2md "國語教材.pdf" --engine pdf2txt
```

輸出純文字：

```powershell
doc2md "國語教材.pdf" --engine pdf2txt --format txt
```

## 引擎說明

### MarkItDown

適合一般文件轉 Markdown。支援 PDF、Office 文件、HTML、CSV、JSON、XML、EPUB 等常見格式。

對中文教材、備課用書、課本 PDF，MarkItDown 不建議作為主流程；實測常不如 `pdf2txt` 穩定。

### pdf2txt

內建的 PDF 文字抽取器，使用 PyMuPDF。特別針對中文直行教材常見的「抽出後一個字一行」問題，會嘗試把直行文字串接成較容易閱讀的內容。

這是中文教材 PDF 的主力流程。建議先輸出 `.md`，再用轉出的 Markdown 作為出題、摘要、備課與 AI 分析的主要依據。

### 掃描檔與 OCR

本工具預設只在本機抽取文字，不會上傳文件，也不會自動呼叫雲端 OCR。遇到 10 頁以內的掃描 PDF、圖片型文件或沒有文字層的 PDF，可以先轉成逐頁圖片，再用小量 OCR 或 AI 視覺讀取救援；要使用雲端服務，須先確認資料可上傳。若超過 10 頁，或版面包含複雜表格、公式、多欄內容，請先標記為需要正式 OCR 或人工確認。

## 授權與第三方工具

本專案本身採 MIT License。

- MarkItDown 是 Microsoft 的開源工具，請遵守其授權。
- 本專案預設不內嵌 MarkItDown 原始碼，只透過套件呼叫。
