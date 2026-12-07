"""第 13 週 ‧ 環境檢查：套件、模型伺服器、.env 裡的 LINE 金鑰、ngrok。

執行：python week13_01_check_env.py
每一項都會顯示 ✅ 或 ❌，❌ 的那行會告訴你下一步怎麼做。結果存到 result/check_env.md。
"""
import importlib
import platform
import shutil
import sys
import pathlib

from week13_common import (ROOT, LLM_BASE_URL, LLM_MODEL, LINE_CHANNEL_SECRET, LINE_CHANNEL_ACCESS_TOKEN, BOT_PORT,
                           banner, mask, md_table, save_result, llm_ready, ngrok_url, llm_client, timings)

rows = []


def check(item, ok, detail, fix=""):
    rows.append([item, "✅" if ok else "❌", detail, "" if ok else fix])
    print(f"{'✅' if ok else '❌'} {item:<22} {detail}" + ("" if ok else f"\n   → {fix}"))


banner("1. Python 與套件")
check("Python", sys.version_info >= (3, 10), platform.python_version(), "需要 3.10 以上")
for pkg, mod in [("torch", "torch"), ("transformers", "transformers"), ("fastapi", "fastapi"), ("uvicorn", "uvicorn"), ("line-bot-sdk", "linebot.v3"),
                 ("openai", "openai"), ("httpx", "httpx")]:
    try:
        m = importlib.import_module(mod)
        ver = getattr(m, "__version__", "") or getattr(importlib.import_module(mod.split(".")[0]), "__version__", "")
        check(pkg, True, ver or "已安裝")
    except Exception:
        check(pkg, False, "沒有安裝", 'pip install -U fastapi "uvicorn[standard]" line-bot-sdk openai httpx')

banner("2. 地端模型（week13_00_model_server.py）")
ok, why = llm_ready()
check("模型伺服器", ok, f"{LLM_BASE_URL}：{why}",
      "終端機 A：python week13_00_model_server.py")
if ok:
    try:
        r = llm_client().chat.completions.create(
            model=LLM_MODEL, max_tokens=30, temperature=0,
            messages=[{"role": "user", "content": "用一句話自我介紹"}])
        t = timings(r)
        speed = f"，{t['predicted_per_second']:.0f} tokens/s" if t.get("predicted_per_second") else ""
        check("模型回答", True, r.choices[0].message.content.strip()[:40] + speed)
    except Exception as e:
        check("模型回答", False, f"{type(e).__name__}: {e}"[:80], "看終端機 A 有沒有錯誤訊息")

banner("3. LINE 金鑰（.env）")
env = ROOT / ".env"
check(".env 檔", env.is_file(), str(env.name) if env.is_file() else "找不到",
      "cp .env.example .env，再把 LINE 金鑰貼進去（week13_LINE與ngrok設定.md 3-2）")
check("Channel secret", len(LINE_CHANNEL_SECRET) == 32, mask(LINE_CHANNEL_SECRET),
      "應該是 32 個英數字：LINE Developers → Basic settings → Channel secret")
check("Channel access token", len(LINE_CHANNEL_ACCESS_TOKEN) > 100, mask(LINE_CHANNEL_ACCESS_TOKEN),
      "LINE Developers → Messaging API → Channel access token (long-lived) → Issue")

banner("4. ngrok")
exe = shutil.which("ngrok") or next((str(p) for p in [pathlib.Path.home() / "ngrok", ROOT / "ngrok"]
                                     if p.is_file()), None)
check("ngrok 程式", bool(exe), exe or "找不到", "照 week13_LINE與ngrok設定.md 第二步 2-2 安裝")
cfg = [pathlib.Path.home() / ".config/ngrok/ngrok.yml", pathlib.Path.home() / ".ngrok2/ngrok.yml",
       pathlib.Path.home() / "Library/Application Support/ngrok/ngrok.yml",
       pathlib.Path.home() / "AppData/Local/ngrok/ngrok.yml"]
has_token = any(p.is_file() and "authtoken" in p.read_text(encoding="utf-8", errors="ignore") for p in cfg)
check("ngrok authtoken", has_token, "已設定" if has_token else "沒有設定",
      'ngrok config add-authtoken "你的 token"（ngrok 網站 → Your Authtoken）')
url = ngrok_url()
check("ngrok 通道", bool(url), f"{url}/callback ← 填到 LINE 的 Webhook URL" if url else "沒有在跑",
      f"終端機 C：~/ngrok http {BOT_PORT}（第三步接 LINE 時再開）")

bad = [r for r in rows if r[1] == "❌"]
print("\n" + ("🎉 全部通過！" if not bad else f"還有 {len(bad)} 項要處理（LINE 和 ngrok 是第二、三步，現在 ❌ 沒關係）"))
save_result("check_env.md", "# 第 13 週環境檢查\n\n" + md_table(["項目", "狀態", "內容", "怎麼修"], rows) + "\n")
