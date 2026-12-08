#!/usr/bin/env python3
"""
把 index.html（測驗網頁的範本）和 sentence_parser.js 包進 tools/quiz-builder.src.html，
產生單一檔案的「句型測驗產生器」： ../quiz-builder.html（雙擊就能用，不需要網路或伺服器）。

index.html 有修改之後，重新執行一次這個程式，產生器裡的範本才會跟著更新。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

template = (ROOT / "index.html").read_text(encoding="utf-8")
parser = (HERE / "sentence_parser.js").read_text(encoding="utf-8")
src = (HERE / "quiz-builder.src.html").read_text(encoding="utf-8")

def safe(t):
    # 放進 <script> 裡的程式碼：</script> 會提早結束標籤；<!-- 後面再接 <script 會讓瀏覽器進入
    # 「雙重跳脫」狀態，之後真正的 </script> 就失效，整段程式壞掉。都用反斜線跳脫（JS 字串裡意義不變）。
    return t.replace("</", "<\\/").replace("<!--", "<\\!--").replace("<script", "<\\script")


tpl_js = safe(json.dumps(template, ensure_ascii=False))
out = src.replace("/*__TEMPLATE__*/null", tpl_js).replace("/*__PARSER__*/", safe(parser))
(ROOT / "quiz-builder.html").write_text(out, encoding="utf-8")
print("OK ->", ROOT / "quiz-builder.html", f"({len(out)//1024} KB)")
