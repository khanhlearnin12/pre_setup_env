"""第 14 週：檢查環境（開好模型伺服器後，在終端機 B 執行）。

    python week14_01_check_env.py

依序檢查：① 套件 ② 模型伺服器 ③ 模型會不會用工具 ④ 搜尋 ⑤ 讀網頁。全部 ✅ 就可以開始。
"""
import json
import time
import warnings

warnings.filterwarnings("ignore", message=".*SOCKS support.*")

ok = True


def check(name, fn):
    """跑一項檢查，印出 ✅ 或 ❌。"""
    global ok
    t0 = time.time()
    try:
        msg = fn()
        print(f"✅ {name}：{msg}（{time.time() - t0:.1f} 秒）")
    except Exception as e:
        ok = False
        print(f"❌ {name}：{type(e).__name__}: {str(e)[:200]}")


def c_packages():
    import ddgs, fastapi, httpx, openai, trafilatura, bs4, linebot  # noqa: F401
    return "ddgs、trafilatura、bs4、openai、fastapi、line-bot-sdk 都在"


def c_server():
    import httpx
    from llm import LLM_BASE_URL
    r = httpx.get(LLM_BASE_URL + "/models", timeout=5)
    return f"{LLM_BASE_URL} 有回應，模型 {r.json()['data'][0]['id']}"


def c_tool():
    from llm import ask, tool
    m = ask([{"role": "user", "content": "最近一屆金馬獎最佳劇情片是哪一部？請先搜尋。"}],
            [tool("search", "用關鍵字搜尋網路。", {"query": {"type": "string"}}, ["query"])])
    if not m.tool_calls:
        raise RuntimeError("模型沒有呼叫工具，回答：" + (m.content or "")[:80])
    tc = m.tool_calls[0]
    return f"模型呼叫 {tc.function.name}({json.loads(tc.function.arguments)})"


def c_search():
    import web_tools
    rows = web_tools.search("逢甲大學")
    return f"{len(rows)} 筆，第一筆：{rows[0]['title']}"


def c_read():
    import web_tools
    text = web_tools.read("https://zh.wikipedia.org/wiki/逢甲大學")
    return f"讀到 {len(text)} 字：{text[:30]}…"


check("① 套件", c_packages)
check("② 模型伺服器", c_server)
check("③ 工具呼叫", c_tool)
check("④ 搜尋 search", c_search)
check("⑤ 讀網頁 read", c_read)
print("\n🎉 全部通過，可以開網頁了：python week14_02_research_web.py" if ok else "\n⚠ 有 ❌ 的先處理（看 week14_終端機指令.md 的常見問題）")
