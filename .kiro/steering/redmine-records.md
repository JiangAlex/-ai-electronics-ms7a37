# Redmine 紀錄要附圖（老闆 2026-12-29 指示）

「以後有要記錄 redmine 如果有圖都要記錄。」

寫 Redmine 紀錄（issue 或 journal）時：

- 這次工作只要有圖（架構圖、流程圖、狀態圖、截圖、量測圖），就一律附上，不能只放文字描述或只放 mermaid 原始碼。
- 圖要上傳成 PNG 附件，並在 notes 裡用 `!檔名.png!` 嵌入，讓老闆打開紀錄就看得到。
- 圖若有原始碼（mermaid `.mmd`、graphviz `.dot`、繪圖腳本），原始碼也要附上。附成檔案，或放在 notes 的 `<pre>` 裡。
- 圖檔同時存進工作站 `docs/`，檔名照 `<主題>_v<版本>_<YYYYMMDD>.png`，原始碼用同一個檔名。
- 上傳方式：先 `POST /uploads.json`（`Content-Type: application/octet-stream`）拿 token，再在 issue 的 `PUT` 裡帶 `uploads: [{token, filename, content_type}]`。工具在 `~/projects/scripts/redmine.py`（`load_env`、`api`；二進位上傳用 urllib 直接呼叫，key 從 `load_env` 取）。
- 送出後要回讀 journal 和附件清單，確認圖真的掛上了。
- 圖上的中文要能正常顯示。字型用 Noto Sans CJK（`/usr/share/fonts/opentype/noto/NotoSansCJK-*.ttc`），附上前先自己看過一次圖。
