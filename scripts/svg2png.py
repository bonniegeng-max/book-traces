#!/usr/bin/env python3
"""SVG -> PNG 批量转换（book-traces 可视化素材配套工具）

用途：把「书过留痕-<书名>/可视化素材/」里的 SVG 批量转成公众号可插入的 PNG
     （2 倍宽 1360px，白底，中文用系统字体渲染）

用法：
  python3 svg2png.py <目录或 .svg 文件...>          # 默认 2x 宽 1360
  python3 svg2png.py <目录> --width 2048           # 自定义宽度

依赖：resvg-py（纯 wheel，无系统依赖）
  /Users/gengyue/.workbuddy/binaries/python/envs/default/bin/pip install resvg-py

注意：
  - 自动注入白底（公众号编辑器会把透明底渲染成黑底）
  - 兜底替换 context-stroke -> 灰色（部分渲染器不支持 SVG2 的 context-stroke，
    箭头会秃；SVG 源文件最好直接写死颜色，这里的替换只是兜底）
"""
import pathlib
import re
import sys

import resvg_py

DEFAULT_WIDTH = 1360
FALLBACK_STROKE = "#5F5E5A"


def convert(svg_path: pathlib.Path, width: int) -> pathlib.Path:
    svg = svg_path.read_text()
    if 'fill="%s"' not in svg.split(">", 1)[1][:300]:
        svg = re.sub(
            r"(<svg[^>]*>)",
            r'\1<rect x="0" y="0" width="100%" height="100%" fill="#ffffff"/>',
            svg,
            count=1,
        )
    svg = svg.replace('stroke="context-stroke"', f'stroke="{FALLBACK_STROKE}"')
    png = resvg_py.svg_to_bytes(svg, width=width, dpi=192.0)
    out = svg_path.with_suffix(".png")
    out.write_bytes(png)
    print(f"OK  {svg_path.name} -> {out.name}  ({len(png) // 1024} KB)")
    return out


def main() -> None:
    argv = sys.argv[1:]
    width = DEFAULT_WIDTH
    if "--width" in argv:
        i = argv.index("--width")
        width = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2 :]
    if not argv:
        print(__doc__)
        sys.exit(1)
    targets = []
    for a in argv:
        p = pathlib.Path(a).expanduser()
        if p.is_dir():
            targets += sorted(p.glob("*.svg"))
        elif p.suffix.lower() == ".svg" and p.exists():
            targets.append(p)
        else:
            print(f"跳过（不是目录也不是 .svg）：{a}")
    if not targets:
        print("没找到可转换的 SVG")
        sys.exit(1)
    for t in targets:
        convert(t, width)


if __name__ == "__main__":
    main()
