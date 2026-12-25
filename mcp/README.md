# MCP 整合說明 / MCP Integration — river-smart-platform

**本專案未內建 MCP server**，binary 不提供 MCP（Model Context Protocol）端點。以下為建議的 tool 映射與自行包裝 HTTP API 的範例；範例未隨專案發布、未經專案測試，採用前請自行驗證。
**This project does not ship a built-in MCP server.** Below is a suggested tool mapping and an example HTTP-to-MCP wrapper you can build yourself; the example is not shipped or tested with this project.

## 建議 tool 映射 / Suggested tool mapping

| 建議 tool | 對應 HTTP | 類型 | 說明 |
|---|---|---|---|
| `river_health` | `GET /api/health` | 唯讀 | 確認服務存活 |
| `river_get_state` | `GET /api/state` | 唯讀 | 讀取案件/日誌/設定狀態 JSON（404 = 尚未存檔） |
| `river_put_state` | `PUT /api/state` | **寫入** | 覆寫全部狀態；須含 `cases` 陣列。呼叫前須使用者確認並先備份 |
| `river_delete_state` | `DELETE /api/state` | **寫入（破壞性）** | 清除全部狀態，無復原。呼叫前須使用者明確確認 |

注意：後端無計算/查詢 API，MCP tool 只能做狀態存取；案件判讀仍需人工作業，示範資料不得含個人資料。

## HTTP-to-MCP wrapper 範例 / Example wrapper

以 Python 官方 MCP SDK（`mcp` 套件，FastMCP）包裝本機 HTTP API 的最小範例（需自行安裝 `mcp`、`httpx`，並先啟動本服務於 `127.0.0.1:8900`）：

```python
# river_mcp_wrapper.py — example only, not shipped with this project
import httpx
from mcp.server.fastmcp import FastMCP

BASE = "http://127.0.0.1:8900"
mcp = FastMCP("river-smart-platform")

@mcp.tool()
def river_health() -> dict:
    """Check whether the local river-smart-platform service is up."""
    return httpx.get(f"{BASE}/api/health", timeout=5).json()

@mcp.tool()
def river_get_state() -> dict:
    """Read the saved demo state JSON (cases/logs/settings)."""
    r = httpx.get(f"{BASE}/api/state", timeout=5)
    return r.json() if r.status_code == 200 else {"error": "no state"}

@mcp.tool()
def river_put_state(state: dict) -> dict:
    """Overwrite the whole demo state. WRITE: confirm with the user and
    back up the current state first. `state` must contain a `cases` array."""
    r = httpx.put(f"{BASE}/api/state", json=state, timeout=10)
    return r.json()

# river_delete_state intentionally omitted from this example:
# add it only behind an explicit user-confirmation step.

if __name__ == "__main__":
    mcp.run()
```

MCP client 設定範例（依各 client 格式調整）：

```json
{
  "mcpServers": {
    "river-smart-platform": {
      "command": "python3",
      "args": ["/path/to/river_mcp_wrapper.py"]
    }
  }
}
```

## 安全 / Safety

- Wrapper 與服務都只應在本機執行；服務無登入驗證，勿將 wrapper 或 `8900` port 對外暴露。
- 寫入 tool（put/delete）應在 client 端設為需人工核准。
- Keep both wrapper and service local-only; require human approval for write tools.
