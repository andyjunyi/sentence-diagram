#!/usr/bin/env python3
"""
用本機的 edge-tts 產生 index.html 需要的英文 mp3。

用法（在專案資料夾執行）：
    python tools/gen_audio.py            # 只產生還沒有的檔案
    python tools/gen_audio.py --force    # 全部重新產生
    python tools/gen_audio.py --voice en-US-AriaNeural

它會讀取 index.html 內的句子資料（<script type="application/json" id="data">）
和 ROLE_CARDS 裡的例句，產生：
    audio/<slug>.mp3         整句、成分詞塊、單字
    audio/<slug>_slow.mp3    整句的慢速版
    audio/manifest.js        檔案清單 + 整句每個字的時間點（網頁用來讓詞塊隨朗讀亮起）
新增句子後，重新執行一次即可（需要網路）。
"""
import argparse, asyncio, json, re, sys
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
OUT = ROOT / "audio"


# index.html「圖解入門」裡 mode:'skeleton' / 'mods' 的句子（由主幹 + 部分修飾語組成，資料裡沒有現成整句）
INTRO_SKELETON = [
    "Birds sing.",
    "The boy kicked the ball.",
]


def slug(text: str) -> str:
    """要和 index.html 裡的 slugOf() 完全一致。"""
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def np_words(np):
    return [m["w"] for m in np.get("mods", [])] + [np["head"]]


def trunk_of(s):
    """和 index.html 的 trunkOf() 相同：回傳各主幹成分的 NP（依句子順序）。"""
    t = [s["subject"], s["verb"]]
    slot = s["slot"]
    if slot == "sc":
        t.append(s["comp"])
    if slot == "do":
        t.append(s["obj"])
    if slot == "io+do":
        t += [s["io"], s["obj"]]
    if slot == "oc":
        t += [s["obj"], s["comp"]]
    return t


def collect():
    html = HTML.read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S).group(1))

    sentences, clips = {}, {}   # slug -> text
    def add_clip(text):
        clips.setdefault(slug(text), text)

    quiz = []
    for qid in ('quiz', 'quizAdv', 'quizDiag', 'quizDiag2', 'moreBasic', 'moreAdv', 'moreDiag1', 'moreDiag2'):
        quiz += json.loads(re.search(r'<script type="application/json" id="%s">(.*?)</script>' % qid, html, re.S).group(1))
    for s in data + quiz:
        nps = trunk_of(s)
        texts = [" ".join(np_words(np)) for np in nps]
        texts[0] = texts[0][0].upper() + texts[0][1:]
        sentence = " ".join(texts) + "."
        sentences[slug(sentence)] = sentence
        for t in texts:
            add_clip(t)
        for np in nps:                       # 圖解裡點單字會唸
            for w in np_words(np):
                add_clip(w)

    for m in re.finditer(r"sent:'([^']+)'", html):   # 步驟 1 的成分例句
        sentences[slug(m.group(1))] = m.group(1)
    male = {}                                         # 同一頁的第二個例句（ex2）用男聲，檔名加 m_ 前綴
    for m in re.finditer(r"ex2:\{sent:'([^']+)'", html):
        male["m_" + slug(m.group(1))] = m.group(1)
    for t in INTRO_SKELETON:                          # 圖解入門：只留主幹／逐步加修飾語的句子
        sentences[slug(t)] = t
    return sentences, clips, male


async def synth(text, path, voice, rate, want_words):
    kwargs = dict(voice=voice, boundary="WordBoundary")
    if rate:
        kwargs["rate"] = rate
    com = edge_tts.Communicate(text, **kwargs)
    words, audio = [], bytearray()
    async for chunk in com.stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            start = chunk["offset"] / 10_000          # 100 ns -> ms
            words.append([chunk["text"], round(start), round(start + chunk["duration"] / 10_000)])
    path.write_bytes(bytes(audio))
    return words


async def main():
    if hasattr(sys.stdout, "reconfigure"):          # Windows 主控台預設 cp950，避免中文／符號印不出來
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="en-US-JennyNeural")
    ap.add_argument("--male-voice", default="en-US-GuyNeural")
    ap.add_argument("--slow-rate", default="-40%")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    sentences, clips, male = collect()

    # 既有的時間點（跳過已存在檔案時要保留）
    manifest_path = OUT / "manifest.js"
    old_timings = {}
    if manifest_path.exists() and not args.force:
        m = re.search(r"=\s*(\{.*\});?\s*$", manifest_path.read_text(encoding="utf-8"), re.S)
        if m:
            old_timings = json.loads(m.group(1)).get("timings", {})

    jobs = []   # (key, text, rate, need_timing, voice)
    for k, t in sentences.items():
        jobs.append((k, t, None, True, args.voice))
        jobs.append((k + "_slow", t, args.slow_rate, True, args.voice))
    for k, t in clips.items():
        if k not in sentences:
            jobs.append((k, t, None, True, args.voice))
    for k, t in male.items():
        jobs.append((k, t, None, True, args.male_voice))
        jobs.append((k + "_slow", t, args.slow_rate, True, args.male_voice))

    timings, failed = dict(old_timings), []
    sem = asyncio.Semaphore(4)

    async def run(key, text, rate, need, voice):
        path = OUT / f"{key}.mp3"
        if path.exists() and path.stat().st_size > 0 and not args.force and (not need or key in old_timings):
            return
        async with sem:
            for attempt in range(3):
                try:
                    words = await synth(text, path, voice, rate, need)
                except Exception as e:     # 網路偶發錯誤，重試
                    if attempt == 2:
                        failed.append((key, str(e)))
                    await asyncio.sleep(1.5)
                    continue
                if need:
                    timings[key] = words
                    n_ws = len(text.split())
                    if len(words) != n_ws:
                        print(f"  ! 字數不一致（{key}）：標記 {len(words)} vs 空白切分 {n_ws}，詞塊亮起可能不準")
                print("  ok", key)
                return

    await asyncio.gather(*(run(*j) for j in jobs))

    files = sorted(p.stem for p in OUT.glob("*.mp3") if p.stat().st_size > 0)
    manifest = {"voice": args.voice, "files": files, "timings": {k: v for k, v in timings.items() if k in files}}
    manifest_path.write_text("window.AUDIO_MANIFEST = " + json.dumps(manifest, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"完成：{len(files)} 個 mp3，manifest 已更新。")
    if failed:
        print("失敗：", failed)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
