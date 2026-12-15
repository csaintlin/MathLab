# 小小數學所開發指引

新增或修改單元、練習頁或首頁單元卡之前，先讀 [版型標準](docs/layout-standard.md)。
以三角形探索室及其小挑戰為母版。使用共用頁首、頁尾、版型與按鈕類別。新增單元須登記於 `config/lessons.json`，執行同步腳本，並完成版型標準中的發布前檢查。

原始碼維護於 `src/`，按年級與單元分類；目錄用途及指令見 [README](README.md)。`dist/` 是建置產物，不直接編輯。修改後執行 `python scripts/build_site.py`，並執行 `python scripts/build_site.py --check` 驗證。
