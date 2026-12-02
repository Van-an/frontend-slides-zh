# CHANGELOG · frontend-slides-zh

基于 `zarazhangrui/frontend-slides`（MIT，33,172★，2026-11-29 快照）。
只加层，不推翻。原文件全部保留，改动逐条对应 `02_魔改方向.md` 的行号。

## 1 · 显式 CJK 字体栈（对应方向表第 1 行）

- `html-template.md`：`--font-display` / `--font-body` 增加 CJK 回退链；
  新增 `--font-cjk-serif`（衬线风格用）。
- `SKILL.md`：新增 `CJK Mode` 一节，规定出现中文时必须显式声明 CJK 族；
  修正 "never system fonts" 那条对中文的误导。

## 2 · 中文行高与字距（第 2 行）

- `html-template.md`：新增 `--title-leading: 1.15`、`--body-leading: 1.7`、`--title-tracking: 0`；
  新增基础规则 `.slide h1/h2/h3 { line-height; letter-spacing }`、`.slide p/li/blockquote { line-height }`。

## 3 · 中文容量表（第 3 行）

- `html-template.md`：新增 `--max-cjk-title-chars: 14`、`--max-cjk-body-chars: 34`、`--max-cjk-bullets: 4`。
- `references/cjk-typography.md`：新增，含完整容量表（封面/章节/内页/正文/卡片/注释）与「超限拆页不缩字号」原则。

## 4 · Windows 导出链路（第 4 行）

- 本期未改脚本文件，只在文档中给出替代路径：用已安装的 Edge headless
  `--headless --screenshot` / `--print-to-pdf`，不装 playwright。
  （下一版若确认要固化成脚本，再补 `scripts/export-win.sh`。）

## 新增工具

- `scripts/check-cjk.py`：7 类静态检查，输出 P0/P1/P2 与缺陷分。
