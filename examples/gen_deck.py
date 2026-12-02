# -*- coding: utf-8 -*-
"""生成对照用 deck：--variant orig 走原版模板规则，--variant zh 走魔改的 CJK 规则。

规则来源：
  orig ← 03_remix/frontend-slides-zh/html-template.md 的原始 typography 块（Clash/Satoshi + sans-serif，
         无 line-height、无字距、无容量上限）
  zh   ← 同一文件打补丁后的 CJK 块（显式 CJK 族 + 行高 1.15/1.7 + 字距 0 + line-break strict + 14 字上限）

用法:
  python gen_deck.py --variant orig --out a.html
  python gen_deck.py --variant zh   --out b.html
"""
import argparse, html, json

SLIDES = [
    {"kind": "title", "title": "PromptFlow 2.0：把客户跟进交给 AI",
     "sub": "2026 秋季产品发布 · 内部预览版"},
    {"kind": "bullets", "title": "三个改动，解决三件一直没解决的事",
     "items": ["跟进记录自动归档，销售不用再手写日报，每周省下四小时",
               "客户意图识别从关键词升级为语义判断，误报率从 31% 降到 9%",
               "所有改动都能回滚，一键退回上一个版本，不会把数据搞坏"]},
    {"kind": "bullets", "title": "上线这一周，团队被问得最多的四个问题",
     "items": ["客户资料会不会被同步到外部服务器，公司数据和客户隐私到底怎么隔离，万一出了事谁来负责，这三个问题我们在合同附件里逐条写了处理方式",
               "老版本的跟进记录能不能平滑迁移过来，迁移过程中如果旧字段对不上会不会丢数据，我们提供了整体回滚和逐条核对两个开关，出错可以退回去",
               "销售已经在用三个工具了，再加一个会不会更乱，能不能直接接企业微信和现有 CRM，我们现在支持主流的三家，其余走开放接口",
               "如果这个月不用，下个月还能不能按现在的价格开通，有没有最低使用人数或者年限要求，这些都没写进合同，只写了提前三十天通知"]},
    {"kind": "quote", "title": "",
     "quote": "工具的价值不在于它替你做了多少，而在于它让你敢少做一点。",
     "by": "产品设计原则 · 第 7 条"},
]


def css(variant):
    if variant == "orig":
        return """
    --font-display: 'Clash Display', sans-serif;
    --font-body: 'Satoshi', sans-serif;
    --title-size: 112px;
    --subtitle-size: 34px;
    --body-size: 28px;
    --slide-padding: 72px;"""
    return """
    --font-display: 'Clash Display', 'Source Han Sans SC', 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif;
    --font-body: 'Satoshi', 'Source Han Sans SC', 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif;
    --font-cjk-serif: 'Source Han Serif SC', 'Noto Serif SC', 'Songti SC', 'SimSun', serif;
    --title-size: 112px;
    --subtitle-size: 34px;
    --body-size: 28px;
    --title-leading: 1.15;
    --body-leading: 1.7;
    --title-tracking: 0;
    --slide-padding: 72px;"""


def extra_rules(variant):
    if variant == "orig":
        return ""
    return """
    .slide { line-break: strict; text-spacing-trim: space-first; }
    .slide h1, .slide h2 { line-height: var(--title-leading); letter-spacing: var(--title-tracking); }
    .slide p, .slide li, .slide blockquote { line-height: var(--body-leading); }
"""


def title_markup(s, variant):
    t = html.escape(s["title"])
    if variant == "zh" and len(s["title"]) > 14:
        # 中文容量规则：>14 字不硬塞一行，按语义断成两行并降到 88px
        cut = s["title"].find("：")
        a, b = (t[:cut + 1], t[cut + 1:]) if 0 < cut < 16 else (t[:14], t[14:])
        return f'<h1 style="font-size:88px">{a}<br>{b}</h1>'
    return f"<h1>{t}</h1>"


def build(variant):
    sp = "128px" if variant == "orig" else "96px"
    out = [f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>对照 deck · {variant}</title><style>
  :root{{{css(variant)}
  }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:#0b0d10; }}
  .slide {{
    width:1920px; height:1080px; position:relative; overflow:hidden;
    background:#0e1117; color:#f2f4f8; padding:var(--slide-padding);
    display:flex; flex-direction:column; justify-content:center;
    font-family:var(--font-body); margin:0 auto;
  }}
  .slide + .slide {{ border-top:1px solid #1d2430; }}
  h1 {{ font-family:var(--font-display); font-size:var(--title-size); font-weight:700; }}
  h2 {{ font-family:var(--font-display); font-size:64px; font-weight:700; margin-bottom:56px; }}
  p.sub {{ margin-top:40px; font-size:var(--subtitle-size); color:#8b98ab; }}
  ul {{ list-style:none; display:flex; flex-direction:column; gap:34px; }}
  li {{ font-size:var(--body-size); color:#cfd8e6; padding-left:44px; position:relative; }}
  li::before {{ content:""; position:absolute; left:0; top:14px; width:18px; height:18px;
               background:#4da3ff; border-radius:50%; }}
  blockquote {{ font-family:var(--font-cjk-serif, var(--font-display)); font-size:64px;
                line-height:1.4; max-width:1500px; }}
  .by {{ margin-top:48px; font-size:26px; color:#8b98ab; }}
  .kicker {{ position:absolute; top:64px; left:72px; font-size:22px; letter-spacing:.18em;
             color:#4da3ff; text-transform:uppercase; }}
{extra_rules(variant)}
</style></head><body>"""]

    for i, s in enumerate(SLIDES, 1):
        if s["kind"] == "title":
            out.append(f'<section class="slide"><div class="kicker">PROMPTFLOW · 2026</div>'
                       f'{title_markup(s, variant)}<p class="sub">{html.escape(s["sub"])}</p></section>')
        elif s["kind"] == "bullets":
            lis = "".join(f"<li>{html.escape(x)}</li>" for x in s["items"])
            out.append(f'<section class="slide"><h2>{html.escape(s["title"])}</h2><ul>{lis}</ul></section>')
        else:
            out.append(f'<section class="slide"><blockquote>{html.escape(s["quote"])}</blockquote>'
                       f'<div class="by">{html.escape(s["by"])}</div></section>')
    out.append("</body></html>")
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["orig", "zh"], required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    open(a.out, "w", encoding="utf-8").write(build(a.variant))
    print("saved", a.out)
