# HENU Kit Swiss Posters & Design Skill Kit

基于 [henukit.cn/library](https://henukit.cn/library) 与 `henukit-design` 瑞士工程蓝图规范制作的可复现宣传物料与设计技能仓库。

![HENU Kit Architecture](docs/architecture.png)

## 仓库内容

- **设计系统技能**：`skill/henukit-swiss-design/`（`SKILL.md`、`references/tokens.css`、`references/components-and-motion.md`）
- **架构图与微调指南**：`docs/architecture.svg`、`docs/architecture.png`、[docs/CUSTOMIZATION_GUIDE.md](docs/CUSTOMIZATION_GUIDE.md)
- **Web 前端源稿**：`artwork/html/`（4:3 横版浅/深、3:4 竖版浅/深，内置精确 `FIG.02` 矢量 SVG）
- **2× Retina 成品 PNG**：`artwork/png/`（横版 `3200×2400`、竖版 `2400×3200`）
- **响应式母版与参数化脚本**：`artwork/templates/poster_responsive.html`（CSS `vmin` + `aspect-ratio`）与 `scripts/render_posters.py`（支持 `--preset` / `--size WxH` 一键导出任意比例）

## 本地复现导出

```bash
pip install -r requirements.txt
python3 scripts/render_posters.py
shasum -a 256 -c SHA256SUMS
```

> 字体依赖：`Space Grotesk`、`Noto Sans CJK SC`、`Roboto Mono` / `IBM Plex Mono`。详细改字、改画幅、换线稿步骤见 [docs/CUSTOMIZATION_GUIDE.md](docs/CUSTOMIZATION_GUIDE.md)。

## 一键推送到新 Public GitHub 仓库

```bash
git init && git add . && git commit -m "init: HENU Kit Swiss design skill, architecture, and 4:3/3:4 posters"
gh repo create henukit-swiss-posters-kit --public --source=. --push
```

> 声明：学生自主运营 · 非河南大学官方项目。
