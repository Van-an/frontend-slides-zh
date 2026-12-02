# 中文 deck 排版层（CJK Typography）

> 本文件是「frontend-slides-zh」相对原版新增的唯一参考文档。
> 原版对中文的覆盖是 **0 条**：`grep -rniE "CJK|中文|Noto Sans SC|PingFang|思源"` 在 SKILL.md / STYLE_PRESETS.md / html-template.md / viewport-base.css 里全是空。
> 依据：W3C《Requirements for Chinese Text Layout》(clreq) 与《标点符号用法》GB/T 15834。

---

## 一、为什么不能交给 `sans-serif`

原版规定 `--font-display: 'Clash Display', sans-serif;`。Clash Display 没有中文字形，浏览器按**逐字形回退**，
中文落到系统默认（Windows 是宋体、macOS 是苹方），于是：

- 你选的「衬线杂志风」在中文上变成宋体标题 —— 风格自动变成另一种；
- 你选的「无衬线科技风」在中文上变成宋体 —— 和西文的几何无衬线撞在一起，像两套设计拼的；
- 字重回退：`font-weight: 700` 在宋体上会被合成加粗（假粗），笔画发糊。

**规则：中文必须显式声明 CJK 族，且按「黑/宋」两条线分开。**

```css
/* 无衬线（科技、极简、商务） */
--font-display: 'Clash Display', 'Source Han Sans SC', 'Noto Sans SC',
                'PingFang SC', 'Microsoft YaHei', sans-serif;
/* 衬线（杂志、文化、高端） */
--font-cjk-serif: 'Source Han Serif SC', 'Noto Serif SC', 'Songti SC', 'SimSun', serif;
```

Windows 用户会装不到 Source Han / Noto 时，自动落到「微软雅黑 / 宋体」，这是可接受的兜底，但**必须写在栈里**，
不能靠浏览器自己猜——猜出来的结果和你声明的风格是两回事。

---

## 二、行高与字距（中文和西文的物理差异）

| 参数 | 西文常规 | 中文必须 | 原因 |
|---|---|---|---|
| 标题行高 | 1.0–1.1 | **1.12–1.2** | 汉字是满格方块，1.0 会让上下行笔画贴在一起 |
| 正文行高 | 1.5–1.6 | **1.7–1.8** | 汉字密度高，需要更多行间气口 |
| 标题字距 | -0.02 ~ -0.04em | **0** | 负字距会让「国」「园」这类字的外框相碰 |
| 正文字距 | 0 | **0 ~ 0.02em** | 中文默认字距已经均匀，不要再压 |

原版 `html-template.md` 里没有任何 `letter-spacing` / `line-height` 声明，全靠浏览器默认（约 1.2）。
西文 112px 标题配 1.2 勉强能用；中文 112px 标题配 1.2，三行以上就会像一坨。

---

## 三、断行与标点（这两条决定「像不像人排的」）

```css
.slide {
  line-break: strict;          /* 禁则：逗号、句号、右引号不许出现在行首 */
  text-spacing-trim: space-first;  /* 行首/行尾的全角标点自动挤压 */
}
```

- 不做 `line-break: strict`，中文会出现「一行最后一个字是逗号」这种一眼业余的排法。
- 不做 `text-spacing-trim`，连续标点（「……」「、」）会在版面上凿出一个个白洞。
- 中英混排时，数字/英文与汉字之间要有 1/4 字的气口。CSS 目前没有稳定方案，**在文案层解决**：
  写「3 个改动」而不是「3个改动」，写「用 Notion 管理」而不是「用Notion管理」。

---

## 四、中文容量表（替代英文 bullet 假设）

原版的内容密度规则是按英文写的：「4-8 bullets」「max 4-6 cards」。中文的字符宽度接近英文的两倍，
同样字号下能放的信息量完全不同。1920×1080 舞台实测：

| 元素 | 字号 | 一行上限 | 一页上限 |
|---|---|---|---|
| 封面主标题 | 96–112px | **14 字** | 2 行 |
| 章节页标题 | 72–88px | **16 字** | 1 行 |
| 内页小标题 | 48–56px | **22 字** | 1 行 |
| 正文 | 28–32px | **34 字** | 4 条 × 2 行 |
| 卡片标题 | 32–36px | **12 字** | 6 张卡 |
| 注释/来源 | 20–24px | **50 字** | 1 行 |

**超过上限就拆页，不要缩字号。** 字号缩到 24px 以下，投屏和手机预览都会糊——这条原版有写
（"no text below comfortable reading size"），但没给中文的具体数字。

---

## 五、字体来源

原版写「Use fonts from Fontshare or Google Fonts — never system fonts」。
在中文语境下这条会把人带沟里：

- Fontshare **没有中文字体**；
- Google Fonts 的中文只有 Noto Sans SC / Noto Serif SC，体积 3–8MB，单文件 deck 内嵌会爆；
- 真正可用的中文 webfont 需要子集化（只保留用到的字），这一步原版没有。

**结论**：中文 deck 默认用**系统 CJK 族**（苹方 / 微软雅黑 / 思源），西文继续用 webfont。
「never system fonts」这条对西文有效，对中文应改成「never rely on implicit fallback」。

---

## 六、自检清单（`scripts/check-cjk.py` 会替你跑）

- [ ] `font-family` 里出现至少一个 CJK 族名
- [ ] 标题有显式 `line-height`，且 ≥ 1.1
- [ ] 正文 `line-height` ≥ 1.6
- [ ] 没有负 `letter-spacing`（标题）
- [ ] 声明了 `line-break: strict`
- [ ] 标题字数 ≤ 14、正文行字数 ≤ 34、每页 bullet ≤ 4
- [ ] 中文字号 ≥ 24px
