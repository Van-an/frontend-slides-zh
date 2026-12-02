#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check-cjk.py —— 中文 deck 客观缺陷检查（frontend-slides-zh 专用）

用法:
    python check-cjk.py deck.html [deck2.html ...] [--json]

评分：P0 = 2 分，P1 = 1 分，P2 = 0.5 分。分越低越好，P0 必须为 0 才能交付。
所有检查都是可复现的静态规则，不做"看起来好不好"的主观判断。
"""
import argparse, json, os, re, sys

CJK_FAMILIES = ("source han", "noto sans sc", "noto serif sc", "pingfang", "hiragino",
                "microsoft yahei", "微软雅黑", "simsun", "宋体", "simhei", "黑体",
                "songti", "stheiti", "lxgw", "alibaba puhui", "harmonyos sans",
                "sourcehansans", "notosanssc")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
LATIN_ADJ_CJK = re.compile(r"[\u4e00-\u9fff][A-Za-z]|[A-Za-z][\u4e00-\u9fff]")


def strip_tags(s):
    s = re.sub(r"<script.*?</script>", "", s, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S | re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return s.strip()


def px(v, default=None):
    if not v:
        return default
    m = re.search(r"([\d.]+)\s*px", v)
    return float(m.group(1)) if m else default


def check(path):
    html = open(path, encoding="utf-8", errors="ignore").read()
    style = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S | re.I))
    body = re.sub(r"<style.*?</style>", "", html, flags=re.S | re.I)

    issues = []

    def add(level, code, msg):
        issues.append({"level": level, "code": code, "msg": msg})

    # ---------- P0-1 CJK 字体族 ----------
    fonts = " ".join(re.findall(r"font-family\s*:\s*([^;}\n]+)", style, flags=re.I))
    fonts += " ".join(re.findall(r"--font-[a-z-]+\s*:\s*([^;}\n]+)", style, flags=re.I))
    low = fonts.lower()
    if not any(f in low for f in CJK_FAMILIES):
        add("P0", "FONT", "字体栈里没有 CJK 族名，中文会落到系统默认（宋体/苹方），风格失控")

    # ---------- 字号与行高 ----------
    title_px = px(re.search(r"--title-size\s*:\s*([^;}\n]+)", style or "").group(1)) \
        if re.search(r"--title-size\s*:\s*([^;}\n]+)", style or "") else None
    body_px = px(re.search(r"--body-size\s*:\s*([^;}\n]+)", style or "").group(1)) \
        if re.search(r"--body-size\s*:\s*([^;}\n]+)", style or "") else None

    if title_px is not None and title_px < 48:
        add("P0", "TITLE_SIZE", f"标题字号 {title_px:g}px < 48px，投屏看不清")
    if body_px is not None and body_px < 24:
        add("P1", "BODY_SIZE", f"正文字号 {body_px:g}px < 24px，手机预览会糊")

    # 行高：先看变量，再看 h1/h2/p 规则；都没有 → 按浏览器默认 1.2
    def leading_for(sel):
        for pat in (rf"--{sel}-leading\s*:\s*([^;}}\n]+)",
                    rf"{sel}[^{{}}]*\{{[^}}]*line-height\s*:\s*([^;}}]+)"):
            m = re.search(pat, style, flags=re.I | re.S)
            if m:
                v = m.group(1).strip()
                try:
                    return float(re.sub(r"[^\d.]", "", v) or 0)
                except ValueError:
                    pass
        return None

    t_lead = leading_for("title")
    b_lead = leading_for("body")
    if t_lead is None:
        m = re.search(r"h1[^{}]*\{[^}]*line-height\s*:\s*([^;}]+)", style, flags=re.I | re.S)
        t_lead = float(re.sub(r"[^\d.]", "", m.group(1))) if m else None
    if t_lead is None:
        add("P1", "TITLE_LEAD", "标题没有显式 line-height，中文按 1.2 处理会挤（建议 1.12–1.2）")
    elif t_lead < 1.1:
        add("P1", "TITLE_LEAD", f"标题行高 {t_lead:g} < 1.1，中文上下行会贴")
    if b_lead is None:
        add("P1", "BODY_LEAD", "正文没有显式 line-height（建议 1.7–1.8）")
    elif b_lead < 1.6:
        add("P1", "BODY_LEAD", f"正文行高 {b_lead:g} < 1.6，汉字密度高会读得累")

    # ---------- 字距 ----------
    for m in re.finditer(r"([^{}]*)\{[^}]*letter-spacing\s*:\s*(-[\d.]+)\s*em", style, flags=re.I | re.S):
        sel = m.group(1).strip().split("\n")[-1]
        if re.search(r"\bh[123]\b|title", sel, flags=re.I):
            add("P1", "TRACKING", f"标题存在负字距 {m.group(2)}em，中文外框会相碰")
            break

    # ---------- 断行规则 ----------
    if "line-break" not in style.lower():
        add("P1", "LINEBREAK", "没有声明 line-break: strict，标点可能挂在行首")
    if "text-spacing-trim" not in style.lower() and "text-autospace" not in style.lower():
        add("P2", "SPACING_TRIM", "没有声明 text-spacing-trim，连续全角标点会凿出白洞")

    # ---------- 容量 ----------
    texts = []
    for tag in ("h1", "h2", "h3", "p", "li"):
        for m in re.finditer(rf"<{tag}[^>]*>(.*?)</{tag}>", body, flags=re.S | re.I):
            raw = m.group(1)
            # 按 <br> 断行分别量长度，否则两行标题会被拼成一个超长串
            for seg in re.split(r"<br\s*/?>", raw, flags=re.I):
                plain = strip_tags(seg)
                t = re.sub(r"\s+", "", plain)
                if CJK_RE.search(t):
                    texts.append((tag, t, plain))
    long_titles = [t for tag, t, _ in texts if tag in ("h1", "h2", "h3") and len(t) > 22]
    long_paras = [(tag, t) for tag, t, _ in texts if tag in ("p", "li") and len(t) > 68]
    if long_titles:
        add("P1", "TITLE_LEN", f"{len(long_titles)} 个标题超过 22 字（例：{long_titles[0][:26]}…），中文会换行塌版")
    if long_paras:
        add("P2", "PARA_LEN", f"{len(long_paras)} 个正文段超过 68 字（例：{long_paras[0][1][:26]}…），一行放不下")

    # ---------- 中英混排 ----------
    # 中英混排必须看原文（带空格），否则会把"交给 AI"误判成没空格
    adj = [raw for _, _, raw in texts if LATIN_ADJ_CJK.search(raw)]
    if adj:
        add("P2", "MIX_SPACING", f"{len(adj)} 处中英/中数之间没有空格（例：{adj[0][:20]}）")

    score = sum({"P0": 2, "P1": 1, "P2": 0.5}[i["level"]] for i in issues)
    return {"file": os.path.basename(path), "issues": issues, "score": score,
            "p0": sum(1 for i in issues if i["level"] == "P0"),
            "p1": sum(1 for i in issues if i["level"] == "P1"),
            "p2": sum(1 for i in issues if i["level"] == "P2")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    out = [check(f) for f in a.files]
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    for r in out:
        print(f"\n=== {r['file']}  P0={r['p0']} P1={r['p1']} P2={r['p2']}  缺陷分={r['score']:g}")
        for i in r["issues"]:
            print(f"  [{i['level']}] {i['code']:<13} {i['msg']}")
        if not r["issues"]:
            print("  通过：未发现缺陷")


if __name__ == "__main__":
    main()
