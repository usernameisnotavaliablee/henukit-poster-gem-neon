# 更改与微调指南（Customization & Tuning Guide）

本文档说明如何在不破坏 HENU Kit 瑞士工程蓝图视觉一致性的前提下，快速修改文案、Slogan、画幅尺寸、配色主题与工程线稿，并重新渲染导出 2× Retina 成品。

## 1. 修改 Slogan、副标题与入口网址

所有海报均为独立静态 HTML 文件，位于 `artwork/html/`：

- `henukit_poster_4x3_light.html`（横版浅色，`1600×1200` CSS → `3200×2400` PNG）
- `henukit_poster_4x3_dark.html`（横版深色，`1600×1200` CSS → `3200×2400` PNG）
- `henukit_poster_3x4_light.html`（竖版浅色，`1200×1600` CSS → `2400×3200` PNG）
- `henukit_poster_3x4_dark.html`（竖版深色，`1200×1600` CSS → `2400×3200` PNG）

直接编辑对应 HTML 中的关键节点即可：

1. **主标题 / Slogan（`<h1>`）**：建议每行 `<= 9` 个汉字、至多 `2` 行，使用 `<br/>` 显式控制断行（例如 `<h1>速通有kit<br/>期末不烧心</h1>`）。
2. **说明文案（`<p class="copy">`）**：控制在 1–2 行，避免行尾出现单个孤字；如出现孤字，微调措辞或适当放宽 `.copy` 的 `max-width`。
3. **入口网址（`<span class="entry-url">`）**：直接修改为真实目标路径（如 `henukit.cn/library` 或 `henukit.cn/practice`），无需额外「打开」或按钮壳装饰。
4. **合规署名（`<div class="disclaimer">`）**：HENU Kit 对外物料必须保留「`学生自主运营 · 非河南大学官方项目`」；若迁移至其他品牌，请一并移除 `henukit®` 与该声明。

## 2. 调整画幅尺寸与响应式比例

修改画幅时，同步修改以下 3 处数值（设画幅短边为 `S`）：

1. `@page { size: Wpx Hpx; margin: 0; }` 与 `body { width: Wpx; height: Hpx; }`。
2. 安全边距 `padding` 按 `0.05S` 换算（如 `S=1200` 时 `padding: 60px`）。
3. 背景蓝图网格 `background-size` 按 `0.08S` 换算（如 `S=1200` 时 `96px 96px`，网页端标准为 `72px 72px`）。

常用画幅速查：

| 场景 | CSS 尺寸 | 2× 导出 PNG | 构图母版 |
| :--- | :--- | :--- | :--- |
| **4:3 横版海报** | `1600×1200` | `3200×2400` | 左文右图 |
| **3:4 竖版海报** | `1200×1600` | `2400×3200` | 上文下图 |
| **16:9 演示封面** | `1920×1080` | `3840×2160` | 左文右图（约 53% 分割） |
| **公众号横封** | `2350×1000` | `4700×2000` | 左右两区，标题优先一行 |
| **方形缩略图** | `1080×1080` | `2160×2160` | 压缩上下空白 |

## 3. 色彩与对比度微调红线

- **纸面与墨色**：浅底 `#f2f0ea` / 深底 `#161513`，禁止纯白 `#ffffff` 或纯黑 `#000000` 铺满整版。
- **强调色分工**：
  - `#ff4d00`（亮橙）：仅用于 `®`、水平短线、线稿刻度、墨底亮字与实色块；**橙块内文字必须用墨色 `#161513`**。
  - `#bb3800`（深橙）：用于浅纸底上的编号、眉标与 `+` 号，确保无障碍对比度。
- **单屏克制**：禁止将 7 组资料卡书脊色铺成海报全局调色板，禁止添加圆角、渐变或重阴影。

## 4. 替换模块线稿（FIG.xx）

当前海报内置 `01 资料库` 专属 `FIG.02` 无填充 5 书脊线稿（`viewBox="0 0 240 160"`）。若切换为其他模块（如 `02 智能刷题 FIG.01`、`03 美食榜` 等）：

1. 替换 `<div class="fig-stage">` 内的 `<svg viewBox="0 0 240 160">`。
2. 保持无填充细线（浅底 `rgba(22,21,19,0.60)`，深底 `rgba(242,240,234,0.65)`，常规线宽 `1`、基线 `1.5`），仅保留一组 `#ff4d00` 橙色路径/刻度。
3. 同步更新左上角 `<div class="fig-top">` 编号与右上角 `<div class="locator">` 模块名。

## 5. 重新渲染导出与校验

```bash
# 1. 安装依赖（首次）
pip install -r requirements.txt

# 2. 批量重新渲染全部 HTML -> 2x PNG
python3 scripts/render_posters.py

# 3. 更新 SHA256 校验清单（macOS）
shasum -a 256 README.md requirements.txt docs/* scripts/* artwork/html/* artwork/png/* skill/henukit-swiss-design/SKILL.md skill/henukit-swiss-design/references/* > SHA256SUMS
```

如需更高或更低导出倍率，调整 `scripts/render_posters.py` 中的 `SCALE`（默认 `8/3` 对应精确 2× Retina；设为 `4/3` 导出 1× 原尺寸）。

## 6. 任意比例响应式预览与参数化命令行生成（新增）

仓库同时提供两套多画幅复用方式：

1. **纯前端响应式母版（`artwork/templates/poster_responsive.html`）**：基于短边 `1vmin` 与 `@media (min-aspect-ratio: 1/1)` / `@media (min-aspect-ratio: 2/1)` 自动在横版（左文右图）、超宽横封与竖版（上文下图）间切换，浏览器打开后可直接拖拽窗口比例预览，并支持 URL 参数调试：
   `poster_responsive.html?theme=dark&title=速通有kit|期末不烧心&url=henukit.cn/library`
2. **参数化确定性渲染脚本（`scripts/render_posters.py`）**：按短边公式 `S = min(W, H)` 自动计算外边距 `0.05S`、网格 `0.08S` 与字级，支持内置预设（`4x3` / `3x4` / `16x9` / `9x16` / `1x1` / `wechat-cover` / `a3`）或任意 `--size WxH`：

```bash
# 16:9 演示/视频封面（暗色）
python3 scripts/render_posters.py --preset 16x9 --theme dark --title "速通有kit|期末不烧心" -o slide_16x9.png

# 公众号 2350x1000 头图
python3 scripts/render_posters.py --preset wechat-cover --theme dark --title "速通有kit · 期末不烧心" --scale 1 -o cover.png

# 任意自定义比例（如 9:16 竖屏故事）
python3 scripts/render_posters.py --size 1080x1920 --theme light --title "期末复习|先找真题" -o story.png
```
