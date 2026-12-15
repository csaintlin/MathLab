# 小小數學所

國小數學互動教材與隨機練習網站。使用 HTML、CSS、JavaScript；建置使用 Python 3.9 以上版本，不需安裝套件。

## 目錄

```text
src/
  portal/                  首頁與年級入口
  grades/
    grade-2/               二年級教材
    grade-3/               三年級教材
    grade-4/               四年級教材
    grade-5/
      circle/              圓心角與扇形、練習及專用程式
      triangle/            三角形、練習及專用程式
      shared/              五年級共用資源
      …
    grade-6/               六年級教材
  shared/
    styles/                跨年級共用樣式
    scripts/               跨年級共用程式
config/lessons.json        單元名稱、年級、導覽及頁尾設定
scripts/                   建置與頁首、頁尾同步工具
docs/                      教材版型與維護規範
dist/                      自動產生的發布網站
artifacts/                 本機截圖與記錄（不納入 Git）
.openai/hosting.json       既有 Codex Sites 發布設定
```

## 本機執行

在專案根目錄執行：

```sh
python scripts/build_site.py
python -m http.server 5174 --bind 127.0.0.1 --directory dist
```

開啟 http://127.0.0.1:5174/ 。修改 `src/` 後重新建置並重新整理瀏覽器。

## 維護與驗證

修改教材前先讀 [版型標準](docs/layout-standard.md)。每個單元的探索頁、練習頁及專用資源放在同一個單元目錄。年級共用資源放在該年級的 `shared/`；跨年級資源放在 `src/shared/`。

新增單元須於 `config/lessons.json` 的 `lessons` 登記。每筆資料依序為：檔名（不含副檔名）、圖示、單元名稱、導覽文字、年級、頁尾提示、練習檔名（沒有則為 `null`）。首頁卡片維護於 `src/portal/index.html`。

```sh
python scripts/sync-page-shell.py
python scripts/build_site.py
python scripts/sync-page-shell.py --check
python scripts/build_site.py --check
```

建置將原始碼複製到平面的 `dist/`，保留原有公開網址，例如 `triangle.html` 與 `quiz.html`。來源 HTML 及 JavaScript 仍以發布後的檔名引用資源，不要改成來源目錄路徑。所有來源檔名必須唯一；工具會檢查重名與失效的本機資源連結。

只編輯及提交 `src/`、設定、工具與文件；`dist/` 為產物，不直接修改、不納入 Git。發布前先建置，再將 `dist/` 內容部署到既有靜態網站服務。

GitHub 的 `main` 保存原始碼；GitHub Pages 沿用 `gh-pages` 分支根目錄發布，該分支放建置後的網站檔案及 `.nojekyll`。更新 `main` 後，須另將新建置的 `dist/` 內容更新至 `gh-pages`；目前未設定自動發布工作流程。最近一次測試範圍見 [發布驗證記錄](docs/verification.md)。
