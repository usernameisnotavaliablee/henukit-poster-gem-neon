---
name: henukit-swiss-design
description: HENU Kit (henukit.cn) 瑞士编辑与工程蓝图设计系统规范（对齐 henukit-design 基准）。当需要为 HENU Kit、河大工具箱或其模块制作宣传海报、推文封面、社交卡片、演示文稿、PDF/LaTeX 讲义或 Web UI 组件，并通过 HTML/CSS + SVG 前端编写再高分渲染导出成品图片时触发此技能。
---
# HENU Kit Swiss Design System

基于 `henukit.cn` 现网实测与 `henukit-design` 规范基准整理的瑞士国际主义编辑与工程蓝图设计系统。核心原则是任务驱动、极简秩序、暖纸张与炭黑高对比、克制工业橙锚点，以及基于 Web HTML/CSS + 矢量 SVG 精确渲染导出成品。

## When to Use

- 为 HENU Kit 五大模块（`01 资料库 LIBRARY`、`02 智能刷题 PRACTICE`、`03 美食榜 FOOD RANKING`、`04 互助平台 CAMPUS MUTUAL AID`、`05 求职雷达 WORK RADAR`）制作宣传海报、公众号头图、社交方图、演示文稿或落地页。
- 编写或审校与 `henukit.cn` 视觉一致的前端页面、组件库或交互原型。
- 需要通过编写 HTML/CSS + SVG 前端界面再渲染导出高清 PNG/SVG 宣传物料（禁用 AI 生图替代排版海报）。

## Core Design Principles

1. **任务先行与 3 秒可读**：先想学生看完能做什么。标题直接说出任务（每行最多约 9 个汉字、至多 2 行），细小等宽字负责定位，工程线稿解释对象或动作，标题与图形之间留出安静空白区。
2. **严控视觉重量**：纸面 `#F2F0EA` 约 70%，墨色 `#161513` 约 20%，强调色合计不超过 10%。单屏只设一个强调色；先灰度排出主次再加橙。
3. **绝对直角与细线分割**：资料卡、筛选控件、按钮、图板与宣传物料采用 `0px` 直角与 `1px` 细线（一般衍生组件最多 `4px` 圆角），禁用彩色渐变、大圆角、弥散投影与无功能 UI 外壳。
4. **品牌合规红线**：HENU Kit 对外海报、页脚与二维码物料必须保留「**学生自主运营 · 非河南大学官方项目**」，禁用校徽或校方印章式联署。迁移至其他品牌时须移除全部 HENU Kit 专属标识与声明。
5. **代码化渲染交付**：宣传海报优先编写独立 HTML/CSS + 精确矢量 SVG（或纯 SVG），通过 WeasyPrint + pypdfium2 / 无头浏览器 / Inkscape 按 2x 高分辨率渲染导出 PNG，并视觉复检确保零溢出与零错字。
