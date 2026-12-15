# HENU Kit 资料库海报

用浏览器直接打开 `poster.html`，即可预览三张海报。中文字体使用本机已安装的字体。

在本目录运行以下命令，安装依赖和 Chromium 后导出 PNG。

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python render_posters.py
```

生成的图片保存在本目录的 `output/posters/` 下，包括竖版（1080×1920）、公众号封面（1800×766）和方形图（1080×1080）。
