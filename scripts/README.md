# 維護工具

所有指令均從專案根目錄執行，使用 Python 3.9 以上版本，不需額外套件。

| 指令 | 用途 |
|---|---|
| `python scripts/build_site.py` | 檢查來源檔名及連結，將 `src/` 建置到 `dist/`。 |
| `python scripts/build_site.py --check` | 檢查本機資源引用，以及發布檔案是否與原始碼一致，不修改檔案。 |
| `python scripts/sync-page-shell.py` | 依 `config/lessons.json` 同步 `src/` 頁面的頁首、頁尾及版型標記。 |
| `python scripts/sync-page-shell.py --check` | 檢查頁首、頁尾是否需要同步，不修改檔案。 |

新增單元先參考 [版型標準](../docs/layout-standard.md)；完整目錄及啟動方式見 [專案說明](../README.md)。
