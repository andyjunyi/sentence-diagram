#!/usr/bin/env python3
"""
產生「更多練習」的題目（四個測驗各 20 題），寫進 index.html 的四個 <script type="application/json"> 區塊。
每題用簡單的文字描述：  句型 | 主詞 | 動詞 | 其他成分… | 中文
  - 每個成分是一串英文字，最後一個字是核心字，前面的字是修飾語（自動判斷類型）
  - 句型：none, sc, do, io+do, oc
重新執行會覆蓋 index.html 裡的 moreBasic / moreAdv / moreDiag1 / moreDiag2。
"""
import json, re
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "index.html"
ART = {"a", "an", "the"}
POSS = {"my", "your", "his", "her", "our", "their", "its"}
DET = {"this", "that", "these", "those", "some", "many", "two", "three", "four", "five", "all", "every", "no", "any", "each"}
ADV = {"very", "quite", "really", "quickly", "always", "often", "never", "sometimes", "suddenly", "slowly", "carefully",
       "quietly", "happily", "finally", "soon", "too"}


def np(text):
    words = text.split()
    mods = []
    for w in words[:-1]:
        lw = w.lower()
        t = "art" if lw in ART else "poss" if lw in POSS else "det" if lw in DET else "adv" if lw in ADV else "adj"
        mods.append({"w": w, "t": t})
    return {"head": words[-1], "mods": mods}


def item(i, prefix, line):
    parts = [p.strip() for p in line.split("|")]
    slot, zh = parts[0], parts[-1]
    comps = parts[1:-1]
    d = {"id": f"{prefix}{i}", "slot": slot, "zh": zh, "subject": np(comps[0]), "verb": np(comps[1])}
    if slot == "sc":
        d["comp"] = np(comps[2])
    elif slot == "do":
        d["obj"] = np(comps[2])
    elif slot == "io+do":
        d["io"], d["obj"] = np(comps[2]), np(comps[3])
    elif slot == "oc":
        d["obj"], d["comp"] = np(comps[2]), np(comps[3])
    return d


SETS = {
 "moreBasic": ("mb", """
none|The little duck|swam|那隻小鴨子游泳了。
sc|The cold water|feels|good|冰冷的水感覺很舒服。
do|The tall woman|carried|a heavy box|那位高個子的女士搬了一個很重的箱子。
io+do|My aunt|sent|me|a long letter|我的阿姨寄給我一封長信。
oc|The bad news|made|my mother|sad|壞消息讓我的媽媽很難過。
none|My little cousin|slept|我的小表妹睡著了。
sc|His older brother|is|a nice person|他的哥哥是個好人。
do|My father|reads|the morning news|我的爸爸讀早報。
io+do|The kind waitress|brought|us|hot tea|那位親切的女服務生端給我們熱茶。
oc|The children|named|their dog|Max|孩子們把他們的狗取名叫麥克斯。
none|The hungry wolf|howled|那隻餓壞的狼嚎叫了。
sc|The old man|looks|tired|那位老先生看起來很累。
do|The little girl|found|a shiny coin|那個小女孩發現了一枚閃亮的硬幣。
io+do|Her grandfather|told|the children|a funny story|她的爺爺說了一個有趣的故事給孩子們聽。
oc|The warm sun|kept|the room|comfortable|溫暖的陽光讓房間保持舒適。
none|Our new teacher|smiled|我們的新老師微笑了。
sc|This new song|sounds|great|這首新歌聽起來很棒。
do|Our class|won|the big game|我們班贏了那場大比賽。
io+do|Our teacher|showed|the students|a big map|我們的老師給學生們看一張大地圖。
oc|Everyone|found|the movie|boring|每個人都覺得那部電影很無聊。
"""),
 "moreAdv": ("ma", """
none|The two tired climbers|finally rested|那兩位疲倦的登山客終於休息了。
sc|The big brown dog|looks|very friendly|那隻棕色的大狗看起來非常友善。
do|The hungry little boy|quickly ate|three big sandwiches|那個餓壞的小男孩很快吃掉三個大三明治。
io+do|The friendly old driver|gave|the little girl|a red balloon|那位和善的老司機給了小女孩一顆紅氣球。
oc|The loud music|made|the little boy|really angry|吵鬧的音樂讓那個小男孩非常生氣。
none|The beautiful young singer|suddenly stopped|那位美麗的年輕歌手突然停了下來。
sc|Her new classmate|seems|really shy|她的新同學看起來真的很害羞。
do|Our new neighbor|often plays|loud music|我們的新鄰居常常播放吵鬧的音樂。
io+do|My uncle|often tells|his children|interesting stories|我的叔叔常常說有趣的故事給他的孩子們聽。
oc|We|always keep|our small garden|very clean|我們總是讓我們的小花園保持非常乾淨。
none|My little nephew|always cries|我的小外甥總是哭。
sc|The old wooden bridge|became|quite dangerous|那座老舊的木橋變得相當危險。
do|The young artist|carefully painted|a large blue wall|那位年輕的藝術家小心地漆了一面大大的藍牆。
io+do|The young nurse|quickly brought|the sick man|some cold water|那位年輕的護理師很快拿了一些冷水給那位生病的男士。
oc|The whole class|happily elected|Mia|leader|全班開心地選米亞當領袖。
none|The proud old farmer|quietly waited|那位驕傲的老農夫安靜地等待著。
sc|My youngest sister|is|a very good dancer|我最小的妹妹是一位非常優秀的舞者。
do|My grandmother|always makes|delicious apple pie|我的奶奶總是做美味的蘋果派。
io+do|Her kind boss|gave|her|a long vacation|她親切的老闆給了她一個長假。
oc|The cold weather|made|my old grandfather|quite tired|寒冷的天氣讓我年邁的爺爺相當疲倦。
"""),
 "moreDiag1": ("m1", """
none|The small bird|flew|那隻小鳥飛走了。
sc|The soft pillow|feels|comfortable|柔軟的枕頭感覺很舒服。
do|The young chef|cooked|a tasty meal|那位年輕的廚師煮了一頓美味的餐點。
io+do|My friend|lent|me|a new book|我的朋友借我一本新書。
oc|The long trip|made|everyone|tired|長途旅行讓每個人都累了。
none|The old clock|stopped|那座老鐘停了。
sc|My new neighbor|is|a kind man|我的新鄰居是個親切的人。
do|My mother|planted|red flowers|我的媽媽種了紅色的花。
io+do|The old man|told|the children|a long story|那位老先生說了一個長故事給孩子們聽。
oc|The people|elected|Tom|mayor|人們選湯姆當市長。
none|Her little brother|jumped|她的小弟弟跳了起來。
sc|The fresh soup|tastes|delicious|新鮮的湯嚐起來很美味。
do|The little boy|kicked|the small ball|那個小男孩踢了那顆小球。
io+do|Her sister|bought|him|a warm coat|她的姊姊買了一件暖和的外套給他。
oc|She|painted|the old door|green|她把那扇舊門漆成綠色。
none|The loud bell|rang|那個大聲的鈴響了。
sc|That tall girl|looks|happy|那個高個子女孩看起來很開心。
do|Our coach|gave|a short speech|我們的教練發表了一段簡短的演講。
io+do|The teacher|gave|us|a hard test|老師給了我們一份很難的考試。
oc|The good food|made|the guests|happy|美味的食物讓客人們很開心。
"""),
 "moreDiag2": ("m2", """
none|The tiny kitten|quietly slept|那隻小小貓安靜地睡著了。
sc|The warm milk|tastes|very sweet|溫牛奶嚐起來非常甜。
do|The careful driver|always checks|the old map|那位細心的司機總是檢查那張舊地圖。
io+do|The proud mother|gave|her daughter|a gold ring|那位驕傲的母親給了她的女兒一枚金戒指。
oc|The strange noise|made|the little dog|very afraid|那個奇怪的聲音讓小狗非常害怕。
none|My cheerful aunt|always laughs|我開朗的阿姨總是笑。
sc|Her old house|looks|quite beautiful|她的老房子看起來相當漂亮。
do|My little sister|often draws|funny pictures|我的小妹妹常常畫有趣的圖畫。
io+do|My father|always buys|us|fresh fruit|我的爸爸總是買新鮮的水果給我們。
oc|We|often call|our old dog|Buddy|我們常常叫我們的老狗巴迪。
none|The tall man|suddenly shouted|那位高個子男士突然大喊。
sc|My best friend|became|a famous doctor|我最好的朋友成為一位有名的醫生。
do|The kind old woman|quietly fed|the hungry cat|那位親切的老太太安靜地餵了那隻餓壞的貓。
io+do|The shy boy|sent|his teacher|a small gift|那個害羞的男孩送給他的老師一份小禮物。
oc|The cool wind|kept|the whole room|fresh|涼爽的風讓整個房間保持清新。
none|The young dancers|happily smiled|那些年輕的舞者開心地微笑。
sc|The young girl|felt|really nervous|那個年輕的女孩覺得非常緊張。
do|Our new teacher|quickly learned|all the names|我們的新老師很快記住了所有的名字。
io+do|The kind guide|showed|the tourists|a beautiful garden|那位親切的導遊帶遊客看一座美麗的花園。
oc|The fans|happily called|the young player|a hero|球迷們開心地稱那位年輕的球員是英雄。
"""),
}


def sentence(d):
    def words(x):
        return [m["w"] for m in x.get("mods", [])] + [x["head"]]
    rest = {"none": [], "sc": [d.get("comp")], "do": [d.get("obj")], "io+do": [d.get("io"), d.get("obj")],
            "oc": [d.get("obj"), d.get("comp")]}[d["slot"]]
    order = [d["subject"], d["verb"]] + rest
    t = " ".join(" ".join(words(x)) for x in order)
    return t[0].upper() + t[1:] + "."


def main():
    html = HTML.read_text(encoding="utf-8")
    existing = set()
    for tid in ("data", "quiz", "quizAdv", "quizDiag", "quizDiag2"):
        m = re.search(r'<script type="application/json" id="%s">(.*?)</script>' % tid, html, re.S)
        for d in json.loads(m.group(1)):
            existing.add(sentence(d).lower())
    existing |= {m.group(1).lower() for m in re.finditer(r"sent:'([^']+)'", html)}
    seen, out = set(), {}
    for tid, (prefix, block) in SETS.items():
        lines = [l for l in block.strip().split("\n") if l.strip()]
        assert len(lines) == 20, (tid, len(lines))
        items = [item(i + 1, prefix, l) for i, l in enumerate(lines)]
        for d in items:
            s = sentence(d).lower()
            assert s not in existing and s not in seen, ("重複的句子", s)
            seen.add(s)
        out[tid] = items
    for tid, items in out.items():
        block = '<script type="application/json" id="%s">\n[\n' % tid + ",\n".join(
            " " + json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in items) + "\n]\n</script>\n"
        pat = re.compile(r'<script type="application/json" id="%s">.*?</script>\n' % tid, re.S)
        if pat.search(html):
            html = pat.sub(lambda m: block, html, count=1)
        else:
            html = html.replace('<script type="application/json" id="data">',
                                block + '<script type="application/json" id="data">', 1)
    HTML.write_text(html, encoding="utf-8")
    print("OK:", {k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
