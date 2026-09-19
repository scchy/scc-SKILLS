#!/usr/bin/env python3
"""md2feishu.py — 飞书发布前的 md 转换器（周报/指南通用）

做两件事：
1. front matter → 「基本信息」表格（无 front matter 的文件用覆盖参数补齐）
2. ```mermaid``` 代码块 → mermaid.ink 渲染图片（![图N](https://mermaid.ink/img/<b64>?type=png)）
   - 飞书 docx 不渲染 mermaid 代码块（显示为纯代码），导入前必须转图片
   - 每个图片 URL 先 HEAD 预验证（HTTP 200 + image/*）；失败则保留原代码块并打警告（降级不阻塞）
   - 隐私取舍：图内容会发到公共渲染服务 mermaid.ink（方案已经用户确认）

用法: md2feishu.py <src.md> <out.md> [报告日期] [状态] [标题覆盖]
"""
import sys, re, os, base64, urllib.request

MERMAID_FENCE = re.compile(r'```mermaid\n(.*?)```', re.S)


def check_url(url, timeout=25):
    """预验证 mermaid.ink URL 可达且返回图片。
    注意必须带 UA：默认 Python-urllib UA 会被 403 拦截（2026-08-30 实测）。
    """
    try:
        req = urllib.request.Request(url, method='HEAD', headers={
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 md2feishu/1.0',
        })
        with urllib.request.urlopen(req, timeout=timeout) as r:
            ct = r.headers.get('Content-Type', '')
            return r.status == 200 and ct.startswith('image/')
    except Exception:
        return False


def mermaid_to_image(match, idx):
    code = match.group(1).strip()
    b64 = base64.urlsafe_b64encode(code.encode('utf-8')).decode('ascii')
    url = f'https://mermaid.ink/img/{b64}?type=png'
    if check_url(url):
        return f'![图{idx}]({url})'
    print(f'WARN: mermaid.ink 预验证失败，图{idx} 保留代码块（降级）', file=sys.stderr)
    return match.group(0)


def parse_frontmatter(text):
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            fm[k.strip()] = v.strip()
    return fm, m.group(2).lstrip('\n')


def main():
    src, out = sys.argv[1], sys.argv[2]
    date_ov = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else None
    status_ov = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else None
    title_ov = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] else None
    text = open(src, encoding='utf-8').read()
    fm, body = parse_frontmatter(text)
    title = title_ov or fm.get('title') or os.path.splitext(os.path.basename(src))[0]

    counter = [0]

    def repl(m):
        counter[0] += 1
        return mermaid_to_image(m, counter[0])
    body = MERMAID_FENCE.sub(repl, body)

    rows = [
        ('报告标题', title),
        ('状态', status_ov or fm.get('status', '进行中')),
        ('负责人', fm.get('owner', 'Research Team')),
        ('审核人', fm.get('reviewers', 'Research Team')),
        ('报告日期', date_ov or fm.get('updated', '')),
        ('标签', fm.get('tags', '')),
        ('摘要', fm.get('summary', '')),
    ]
    parts = []
    if fm:
        parts.append('# ' + title)
    parts += ['', '## 基本信息', '', '| 字段 | 内容 |', '| --- | --- |']
    for k, v in rows:
        parts.append(f'| {k} | {str(v).replace("|", chr(92) + "|")} |')
    parts += ['', '---', '']
    out_text = '\n'.join(parts) + body
    open(out, 'w', encoding='utf-8').write(out_text)
    print(f'OK {out} ({len(out_text)} chars) mermaid->img: {counter[0]} | title={title!r} status={rows[1][1]!r} date={rows[4][1]!r}')


if __name__ == '__main__':
    main()
