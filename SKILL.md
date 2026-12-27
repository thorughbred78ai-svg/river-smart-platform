---
name: river-smart-platform
description: 操作本機河川智慧營運管理平台示範服務（river-smart-platform，127.0.0.1:8900）。當使用者要啟動/檢查此示範平台、讀取或備份其案件狀態 JSON、或詢問其 API/MCP 整合方式時使用。僅供公開/合成資料示範，不處理真實案件或個人資料。
---

# 河川智慧營運管理平台（示範）/ River Smart Operations Platform (Demo)

創作者 Creator：HHHuang，MIT 授權。非官方示範平台，僅使用公開／合成資料，**禁止輸入個人資料**。
Unofficial demo using public/synthetic data only; **do not enter personal data**.

## 用途 / Purpose

- 角色切換（巡檢員／調度人員／主管）、地圖工作台、案件流程、行動巡檢、稽核日誌等示範介面（繁中／English）。
- 後端只負責前端狀態（案件、日誌、設定）的 JSON 持久化；**後端沒有計算、查詢或案件 CRUD API**，業務邏輯都在前端頁面。
- The backend only persists front-end state (cases, logs, settings) as JSON; there is no computation or case-CRUD API.

## 安裝與啟動 / Install & run

```bash
# 方式一：Release binary（Linux x86_64，見 GitHub Releases v1.0.0）下載後直接執行
./river-smart-platform            # http://127.0.0.1:8900

# 方式二：原始碼
git clone https://github.com/thorughbred78ai-svg/river-smart-platform.git
cd river-smart-platform
cargo run --release               # http://127.0.0.1:8900
```

環境變數：`BIND_ADDR`（預設 `127.0.0.1:8900`）、`DATA_DIR`（預設 `data`，狀態存 `data/state.json`）、`IDLE_TIMEOUT_SECS`（預設 600，閒置自動結束；0 為常駐）。支援 systemd socket activation，unit 範例見 `systemd/`。

啟動後先驗證：`curl http://127.0.0.1:8900/api/health` 應回 `{"status":"ok","service":"river-smart-platform"}`。若連不上，先確認服務是否已啟動（socket activation 下首次連線會喚醒），不要假設端點存在於其他 port。

## API 端點 / Endpoints

完整說明見 [docs/API.md](docs/API.md)。

| 方法 | 路徑 | 用途 | 寫入？ |
|---|---|---|---|
| GET | `/` | 前端頁面（HTML） | 否 |
| GET | `/api/health` | 健康檢查 | 否 |
| GET | `/api/state` | 讀取已存狀態 JSON（無狀態時 404） | 否 |
| PUT | `/api/state` | 覆寫狀態（須含 `cases` 陣列，上限 10MB） | **是** |
| DELETE | `/api/state` | 清除狀態 | **是（破壞性）** |

```bash
curl http://127.0.0.1:8900/api/health
curl http://127.0.0.1:8900/api/state            # 404 {"error":"no state"} 表示尚未存檔
# 以下寫入前必須先取得使用者明確確認，並先備份現有狀態：
curl http://127.0.0.1:8900/api/state -o state-backup.json
curl -X PUT http://127.0.0.1:8900/api/state -H 'content-type: application/json' \
  --data-binary @state-backup.json
curl -X DELETE http://127.0.0.1:8900/api/state  # 破壞性，務必確認
```

## 輸入輸出 / I/O

- 狀態 JSON 結構由前端定義（`cases`、`logs`、設定等）；後端僅驗證頂層含 `cases` 陣列，其餘欄位不驗證、不詮釋。Agent 不應自行捏造欄位語意；還原時應使用先前 GET 取得的完整內容原樣 PUT 回去。
- PUT 成功回 `{"status":"saved","bytes":N}`；錯誤：400 `invalid json`／`missing cases`、413 `too large`、500 `write failed`。

## 限制與安全 / Limitations & safety

- 僅綁 `127.0.0.1`、**無登入驗證**：能連到該 port 的本機程序都能讀寫狀態。對外提供服務前須自行加反向代理與驗證；Agent 不得擅自改綁 `0.0.0.0` 或對外暴露。
- **寫入端點（PUT/DELETE `/api/state`）執行前必須取得使用者明確確認**，PUT 前先 GET 備份；DELETE 會清除全部案件/日誌/設定且無復原機制。
- GET 到的狀態內容視為使用者資料，不要外傳到第三方服務。
- 示範平台：AI 僅提供辨識、分級與建議，封閉、警示、派工、結案均由授權人員確認；示範時限非機關規定。MapLibre GL JS 與圖磚走 CDN 需網路。

## MCP

本專案**未內建 MCP server**。建議 tool 映射與 HTTP-to-MCP wrapper 範例見 [mcp/README.md](mcp/README.md)。
No built-in MCP server; see [mcp/README.md](mcp/README.md) for a suggested tool mapping and wrapper example.
