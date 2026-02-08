#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
将 Markdown 文件转换为 HTML（可在浏览器中打印为 PDF）
"""
import os
import sys
import markdown
from pathlib import Path

def markdown_to_html(md_file, html_file):
    """将 Markdown 文件转换为格式良好的 HTML"""
    
    # 读取 Markdown 文件
    print(f"[1/4] 正在读取 Markdown 文件...")
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # 将 Markdown 转换为 HTML
    print(f"[2/4] 正在转换 Markdown 为 HTML...")
    md = markdown.Markdown(extensions=['extra', 'codehilite', 'tables', 'toc'])
    html_content = md.convert(md_content)
    
    # 添加 CSS 样式
    css_style = """
    <style>
        @media print {
            @page {
                size: A4;
                margin: 2cm;
            }
            body {
                font-size: 11pt;
            }
            h1 { page-break-before: auto; }
            h2, h3 { page-break-after: avoid; }
            pre { page-break-inside: avoid; }
        }
        body {
            font-family: "Microsoft YaHei", "SimSun", "Arial", sans-serif;
            font-size: 12pt;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background-color: #fff;
        }
        h1 {
            font-size: 24pt;
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-top: 30px;
            margin-bottom: 20px;
            page-break-after: avoid;
        }
        h2 {
            font-size: 20pt;
            color: #34495e;
            border-bottom: 2px solid #bdc3c7;
            padding-bottom: 8px;
            margin-top: 25px;
            margin-bottom: 15px;
            page-break-after: avoid;
        }
        h3 {
            font-size: 16pt;
            color: #555;
            margin-top: 20px;
            margin-bottom: 12px;
            page-break-after: avoid;
        }
        h4 {
            font-size: 14pt;
            color: #666;
            margin-top: 15px;
            margin-bottom: 10px;
        }
        p {
            margin: 10px 0;
            text-align: justify;
        }
        code {
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Consolas", "Monaco", "Courier New", monospace;
            font-size: 11pt;
            color: #e83e8c;
        }
        pre {
            background-color: #f8f8f8;
            border: 1px solid #ddd;
            border-left: 4px solid #3498db;
            border-radius: 5px;
            padding: 15px;
            overflow-x: auto;
            font-family: "Consolas", "Monaco", "Courier New", monospace;
            font-size: 10pt;
            line-height: 1.4;
            page-break-inside: avoid;
        }
        pre code {
            background-color: transparent;
            padding: 0;
            color: #333;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
            page-break-inside: avoid;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px 12px;
            text-align: left;
        }
        th {
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f2f2f2;
        }
        blockquote {
            border-left: 4px solid #3498db;
            margin: 15px 0;
            padding: 10px 20px;
            background-color: #f9f9f9;
            font-style: italic;
        }
        ul, ol {
            margin: 10px 0;
            padding-left: 30px;
        }
        li {
            margin: 5px 0;
        }
        a {
            color: #3498db;
            text-decoration: none;
        }
        a:hover {
            text-decoration: underline;
        }
        .toc {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 5px;
            padding: 15px;
            margin: 20px 0;
        }
        .toc ul {
            list-style-type: none;
            padding-left: 0;
        }
        .toc li {
            margin: 5px 0;
        }
        .toc a {
            color: #495057;
        }
        hr {
            border: none;
            border-top: 2px solid #eee;
            margin: 30px 0;
        }
    </style>
    """
    
    # 完整的 HTML 文档
    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{Path(md_file).stem}</title>
    {css_style}
</head>
<body>
    {html_content}
</body>
</html>"""
    
    # 保存 HTML 文件
    print(f"[3/4] 正在保存 HTML 文件...")
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    print(f"[4/4] 完成!")
    return html_file

if __name__ == "__main__":
    # 设置输出编码
    if sys.stdout.encoding != 'utf-8':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    md_file = r"D:\python-Project\docs\Cursor-Playwright-YAML-Allure技术调研报告.md"
    html_file = r"D:\python-Project\docs\Cursor-Playwright-YAML-Allure技术调研报告.html"
    
    if not os.path.exists(md_file):
        print(f"[错误] 文件不存在: {md_file}")
        sys.exit(1)
    
    print(f"[信息] 输入文件: {md_file}")
    print(f"[信息] 输出文件: {html_file}")
    print()
    
    try:
        result = markdown_to_html(md_file, html_file)
        print()
        print("=" * 60)
        print("转换成功!")
        print("=" * 60)
        print(f"HTML 文件已生成: {html_file}")
        print()
        print("转换为 PDF 的方法:")
        print("1. 在浏览器中打开 HTML 文件")
        print("2. 按 Ctrl+P (Windows) 或 Cmd+P (Mac) 打开打印对话框")
        print("3. 选择 '另存为 PDF' 或 'Microsoft Print to PDF'")
        print("4. 点击保存")
        print()
        print("提示: HTML 文件已包含打印样式，可直接打印为 PDF")
        print("=" * 60)
    except Exception as e:
        print(f"[错误] 转换失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
