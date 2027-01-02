# Taiwan River Smart Platform — Patrols, cases and risk on one map

> **Maintenance status: frozen / 維護狀態：凍結。** No new features; security/dependency fixes only. For active development see [taiwan-water-hub](https://github.com/thorughbred78ai-svg/taiwan-water-hub) (Taiwan Water Hub). 本專案已凍結新功能，僅修安全與依賴問題；現役開發請見 [taiwan-water-hub](https://github.com/thorughbred78ai-svg/taiwan-water-hub)。


> **Pain point:** River management is split across patrol logs and case files. This demo unifies map, cases, patrol and risk in bilingual Rust.

[English](#english) | [繁體中文](#zh-tw)

**One-line install:** `git clone https://github.com/thorughbred78ai-svg/river-smart-platform && cd river-smart-platform && cargo run --release → http://127.0.0.1:8900`

![screenshot](docs/screenshot.png)

**Ecosystem:** [Taiwan GIS AI](https://github.com/thorughbred78ai-svg/taiwan-gis-ai) · [Gov Data MCP](https://github.com/thorughbred78ai-svg/taiwan-gov-data-mcp) · [Showcase](https://thorughbred78ai-svg.github.io/)

---

<a id="zh-tw"></a>

# 河川智慧營運管理平台｜示範 / River Smart Operations Platform (Demo)

[繁體中文](#繁體中文) | [English](#english)

![License: MIT OR Apache-2.0](https://img.shields.io/badge/License-MIT-yellow.svg)
![Rust](https://img.shields.io/badge/Rust-axum-orange.svg)
![Release](https://img.shields.io/github/v/release/thorughbred78ai-svg/river-smart-platform)

![Screenshot](docs/screenshot.png)

## 繁體中文

非官方示範平台，僅使用公開／合成資料，禁止輸入個人資料。創作者：HHHuang，MIT OR Apache-2.0 雙授權。

### 功能
- 角色切換（巡檢員／調度人員／主管）與權限分頁：總覽、地圖工作台、案件管理、行動巡檢、七大業務、設施資產、風險與預測、聯合應變、稽核日誌、設定中心、資料流向
- MapLibre GL JS 地圖：臺灣通用電子地圖（NLSC WMTS）、OpenStreetMap、水利署 WMS 疊圖；匯入政府開放資料 CSV/KML（WGS84 與 TWD97 TM2 座標自動判斷，本機解析）
- 案件流程：AI 待確認、確認成案、派工、階段回報、結案驗證、逾期判讀（示範時限，未核定）
- 行動巡檢通報與個資偵測阻擋、離線暫存模擬；降雨風險模擬與封閉建議流程
- 稽核日誌、JSON 匯出／匯入、第三方資料流向清冊
- 繁體中文／English 即時切換；後端 JSON 持久化（案件、日誌、設定自動存檔還原）

### 架構
Rust axum 單一服務，前端內嵌 binary，`127.0.0.1:8900`，systemd socket activation＋閒置 600 秒自動停，mimalloc 全域分配器（`--no-default-features` 可關閉；unit 已設 `MIMALLOC_ARENA_EAGER_COMMIT=0`、`MIMALLOC_PURGE_DELAY=0`）。
API：`GET /api/health`、`GET/PUT/DELETE /api/state`（上限 10MB、結構驗證、原子寫入，存 `data/state.json`）。

### 一行啟動
```bash
cargo run --release   # 開啟 http://127.0.0.1:8900
```
或下載 Release binary 後直接執行。systemd 範例見 `systemd/`。

### 限制
僅綁本機、無登入驗證，對外需自行加反向代理與驗證；MapLibre GL JS 與圖磚走 CDN 需網路；AI 僅提供辨識、分級與建議，封閉、警示、派工、結案均由授權人員確認；示範時限非機關規定。

## Telegram 查詢與推播範例

[`telegram/`](telegram/) 提供標準函式庫 Python Bot 範例：`/health`、`/cases`、`/open`、`/pending` 指令查詢與新案件訂閱推播（唯讀）。token 只走環境變數、chat id 白名單，詳見 [telegram/README.md](telegram/README.md)。

## English

Unofficial demo platform using public/synthetic data only; do not enter personal data. Creator: HHHuang, MIT License.

### Features
- Role switching (Inspector / Dispatcher / Supervisor) with permission-based pages: Overview, Map Workbench, Case Management, Mobile Patrol, Seven Services, Facility Assets, Risk & Forecast, Joint Response, Audit Log, Settings, Data Flow
- MapLibre GL JS map: Taiwan Electronic Map (NLSC WMTS), OpenStreetMap, Water Resources Agency WMS overlay; import government open-data CSV/KML (WGS84 and TWD97 TM2 auto-detected, parsed locally)
- Case workflow: AI pending confirmation, confirm, dispatch, phase reports, closure verification, overdue detection (demo time limits, not approved)
- Mobile patrol reporting with personal-data detection/blocking and offline-queue simulation; rainfall-risk simulation and closure-recommendation flow
- Audit log, JSON export/import, third-party data-flow register
- Traditional Chinese / English instant switching; backend JSON persistence (cases, logs and settings auto-saved and restored)

### Architecture
Single Rust axum service with embedded frontend on `127.0.0.1:8900`, systemd socket activation with 600s idle auto-stop, mimalloc global allocator (disable with `--no-default-features`; units set `MIMALLOC_ARENA_EAGER_COMMIT=0` and `MIMALLOC_PURGE_DELAY=0`).
API: `GET /api/health`, `GET/PUT/DELETE /api/state` (10MB cap, structure validation, atomic writes to `data/state.json`).

### One-line start
```bash
cargo run --release   # open http://127.0.0.1:8900
```
Or download the Release binary and run it. See `systemd/` for unit examples.

### Limitations
Localhost only, no login; add your own reverse proxy and authentication for external use. MapLibre GL JS and map tiles need network access. AI provides identification, grading and recommendations only; closures, alerts, dispatch and closure are confirmed by authorized staff. Demo time limits are not agency rules.

## Telegram query & push example

[`telegram/`](telegram/) contains a standard-library Python bot example: read-only `/health`, `/cases`, `/open`, `/pending` queries plus new-case subscription pushes. Token via environment only, chat-ID allow-list; see [telegram/README.md](telegram/README.md).

## AI Agent / Skill / MCP

- **Skill**：[SKILL.md](SKILL.md) — AI agent 操作指南（觸發情境、啟動方式、API、限制與安全）。服務綁 `127.0.0.1:8900`、無登入驗證。後端僅持久化前端狀態 JSON（`GET/PUT/DELETE /api/state`），無計算 API；寫入前須使用者確認。
- **API**：[docs/API.md](docs/API.md) — 依實際路由盤點的端點表、curl 範例與錯誤格式。
- **MCP**：本專案**未內建 MCP server**；建議 tool 映射與 HTTP-to-MCP wrapper 範例見 [mcp/README.md](mcp/README.md)。

- **Skill**: [SKILL.md](SKILL.md) — AI agent operating guide (triggers, startup, API, limitations & safety). Binds `127.0.0.1:8900`, no login. The backend only persists front-end state JSON (`GET/PUT/DELETE /api/state`); no computation API. Writes require user confirmation.
- **API**: [docs/API.md](docs/API.md) — endpoint table inventoried from the actual routes, curl examples, error formats.
- **MCP**: no built-in MCP server; see [mcp/README.md](mcp/README.md) for a suggested tool mapping and an HTTP-to-MCP wrapper example.

<!-- related-projects -->
## 相關專案 / Related projects

- 台灣水資源開放系列入口 / Taiwan Water Open Series portal: https://github.com/thorughbred78ai-svg/taiwan-water-open-series
- 全部公開專案 / All public projects: https://github.com/thorughbred78ai-svg?tab=repositories
- 創作者 / Creator: HHHuang（MIT License）

## 地圖引擎 / Map engine

- 繁體中文：互動地圖使用 MapLibre GL JS 4.7.1 與 OpenFreeMap 向量圖磚（OpenStreetMap 資料）；NLSC 臺灣通用電子地圖與 WMS 疊圖仍可切換。縮放、拖曳、popup 與搜尋行為維持不變；無資料或無法判讀時不標示安全。
- English: Interactive maps use MapLibre GL JS 4.7.1 with OpenFreeMap vector tiles (OpenStreetMap data); NLSC e-Map raster and WMS overlays remain switchable. Zoom, pan, popups and search are preserved; missing or cannot-judge data is never shown as safe.

## Bind address / 綁定位址

By default the server binds `127.0.0.1` on its default port. Set `PORT` to change the port, or `BIND_ADDR=host:port` to override the full bind address (e.g. `BIND_ADDR=127.0.0.1:9000`). If the address is already in use, the program prints an error and exits non-zero. Binding a non-loopback address exposes the service to your network — do so only intentionally.

預設綁定 `127.0.0.1` 與預設埠。可用 `PORT` 改埠，或以 `BIND_ADDR=host:port` 覆寫完整綁定位址（例如 `BIND_ADDR=127.0.0.1:9000`）。位址已被占用時，程式會印出錯誤並以非零狀態退出。綁定非 loopback 位址會將服務暴露於網路，請僅在有意為之時使用。

## Batch A flagship parity / 旗艦比照改版 (2026-12-31, unreleased / 未發布)

- 日夜主題：Primer 色票 + Linear 字體/圓角/陰影，右下角切換鈕（附加 CSS/JS，
  不改原版面結構與操作），localStorage `hhhuang-theme`，預設跟隨系統。
  Day/night Primer+Linear theme via additive CSS/JS; original layout/operations unchanged.
- 六語 UI（部分翻譯）：繁體中文/English/日本語/한국어/Français/Deutsch，
  僅 AI 狀態卡與主要文案；未譯內容維持繁中/英文並如實標示。README 另有
  ja/ko/fr/de 摘要存根（非全文）。Six-language UI is partial, labelled honestly.
- 本機 AI 狀態卡：`GET /api/ai/status`、`POST /api/ai/start|stop`（僅切換本服務
  AI 閘門，不啟停共用 Ollama）；負載/溫度自動降載（≥85°C 小模型、≥90°C 延後
  推論且不升級雲端）；讀不到負載/溫度 = `cannot_judge`，不代表閒置/安全。
  AI 輸出需專家最終判斷，不取代專業判斷。
- 證據/PMTiles 標示：`GET /api/evidence` 公布證據類別（observed/satellite/
  model/registry/statistics/cannot_judge）；本套為 GIS 相關，PMTiles 單檔圖磚尚未整合，明示 cannot_judge 不假造，既有圖層維持原狀。
- 離線行為：本機服務（127.0.0.1:8900）可離線啟動；CDN/圖磚/上游即時資料
  需連網，斷網時可能空白、缺漏或過期，不得視為即時或安全結論
  （cannot_judge ≠ 安全）。未提供 service worker（除非本套另有說明）。
  Offline: local service starts offline; CDN/tiles/upstream data need connectivity.
- 截圖：docs/screenshot.png 存在，但為改版前擷取、本批未重拍，日夜主題外觀以實機為準（缺口如實）。
- 授權/作者：MIT · HHHuang。無密鑰、無個資；金鑰一律由使用者本機填入。

## Demo / 示範

- [Demo guide / 示範文件](docs/DEMO.md) — local trial, screenshot, honest hosted-demo status. 本機試用、截圖與託管 demo 誠實狀態。
