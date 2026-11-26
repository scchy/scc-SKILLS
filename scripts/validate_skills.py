#!/usr/bin/env python3
"""validate_skills.py — scc-SKILLS 仓库 lint 与链接检查

参考 google/skills 的入库自动检查:lint(frontmatter/行数/目录布局/命名/评估用例)、
脚本语法、内部链接(消灭 404 与幻觉链接)、外链可达性(--check-links)。
规则定义见 docs/CONVENTIONS.md。

适配本仓库的类型分目录布局:skill 发现是递归的(如 study/process-study-materials),
frontmatter 解析兼容 `description: >-` 折叠块;competition/(gitignore 存档)整体跳过。

用法:
  python scripts/validate_skills.py               # lint(frontmatter/布局/语法/内链)
  python scripts/validate_skills.py --check-links # 追加外链可达性检查(需网络)
  python scripts/validate_skills.py --strict      # 警告也视为失败

退出码: 0=通过; 1=存在 ERROR(--strict 时存在 WARNING 也失败)
"""
import argparse
import os
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
ALLOWED_ENTRIES = {'SKILL.md', 'CHANGELOG.md', 'references', 'scripts', 'assets', 'evals'}
# 遍历时跳过:隐藏目录、构建产物、比赛存档(gitignore,CI 上不存在,不入库即不校验)
SKIP_DIRS = {'.git', '__pycache__', '.venv', 'node_modules', 'competition'}
# URL 提取:遇到空白、尖括号(占位符)、引号、反引号、括号、CJK 字符/标点即止
URL_RE = re.compile(r'https?://[^\s<>"`\u4e00-\u9fff\u3000-\u303f\uff00-\uffef()\[\]]+')
_LINK_RE = re.compile(r'\[[^\]]*\]\(([^)]+)\)')
_INDENTED = re.compile(r'^\s+')

issues = {'ERROR': [], 'WARN': []}


def report(level, where, code, msg):
    issues[level].append('[%s] %s: %s' % (where, code, msg))
    print('%s [%s] %s: %s' % (level, where, code, msg))


def discover_skills():
    """递归发现 skill:任何含 SKILL.md 的目录(SKIP_DIRS 与隐藏目录除外)。"""
    skills = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        if 'SKILL.md' in filenames:
            skills.append(pathlib.Path(dirpath))
    return sorted(skills)


def parse_frontmatter(text):
    """极简 frontmatter 解析(含 BOM 剥离 + folded 缩进续行),返回 (fm dict, body)。

    - `key: value` → fm[key] = value
    - `key: >-` 等折叠标记后,缩进续行追加到该 key(如多行 description)
    - 无 frontmatter / 未闭合 → (None, 原文)
    """
    text = text.lstrip('\ufeff')
    if not text.startswith('---'):
        return None, text
    lines = text.splitlines()
    i = 1
    fm_lines = []
    while i < len(lines) and lines[i].strip() != '---':
        fm_lines.append(lines[i])
        i += 1
    if i >= len(lines):
        return None, text
    fm = {}
    key = None
    for line in fm_lines:
        m = re.match(r'^([A-Za-z_][\w.-]*)\s*:\s*(.*)$', line)
        if m and not _INDENTED.match(line):
            key = m.group(1)
            fm[key] = m.group(2).strip()
            continue
        if key and _INDENTED.match(line) and line.strip():
            fm[key] = ((fm.get(key) or '') + ' ' + line.strip()).strip()
    return fm, '\n'.join(lines[i + 1:])


def clean_fm_value(val):
    """去掉折叠标记与引号残留(如 '>-'),只留实际内容。"""
    return str(val or '').strip(" >-|'\"").strip()


def check_skill(skill_dir):
    name = skill_dir.name
    text = (skill_dir / 'SKILL.md').read_text(encoding='utf-8')
    fm, body = parse_frontmatter(text)

    # E01 frontmatter
    if fm is None:
        report('ERROR', name, 'E01', 'SKILL.md 缺少可解析的 YAML frontmatter(--- ... ---)')
        return

    # E02 name
    sname = clean_fm_value(fm.get('name'))
    if not sname:
        report('ERROR', name, 'E02', 'frontmatter 缺少 name')
    elif sname != name:
        report('ERROR', name, 'E02', 'name(%s) 与目录名(%s)不一致' % (sname, name))
    elif not NAME_RE.match(sname) or len(sname) > 64:
        report('ERROR', name, 'E02', 'name 不合规: %s(小写字母数字+连字符,≤64,无连续/首尾连字符)' % sname)

    # E03 description
    desc = clean_fm_value(fm.get('description'))
    if not desc:
        report('ERROR', name, 'E03', 'frontmatter 缺少 description')
    else:
        if len(desc) > 1024:
            report('ERROR', name, 'E03', 'description %d 字符 > 1024' % len(desc))
        if len(desc) < 30:
            report('WARN', name, 'W01', 'description 仅 %d 字符,触发关键词可能不足(建议写清做什么+何时触发)' % len(desc))

    # E04 body 行数
    lines = body.count('\n')
    if lines >= 500:
        report('ERROR', name, 'E04', '正文 %d 行 ≥ 500(细节应下沉 references/)' % lines)
    elif lines > 300:
        report('WARN', name, 'W02', '正文 %d 行 > 300,考虑下沉到 references/' % lines)

    # E05 compatibility
    compat = clean_fm_value(fm.get('compatibility'))
    if compat and len(compat) > 500:
        report('ERROR', name, 'E05', 'compatibility %d 字符 > 500' % len(compat))

    # E11 ownership(metadata.owner,嵌套键按原文缩进判定)
    fm_block = text.split('---')[1] if text.count('---') >= 2 else ''
    if not re.search(r'^\s+owner:\s*\S+', fm_block, re.M):
        report('ERROR', name, 'E11', 'metadata.owner 缺失(skills are products,需要长期责任人)')

    # E08 目录布局:嵌套 SKILL.md / 未知条目
    for p in sorted(skill_dir.rglob('SKILL.md')):
        if p.parent != skill_dir:
            report('ERROR', name, 'E08', '嵌套 skill: %s(一个目录一个 skill)' % p.relative_to(ROOT))
    for entry in sorted(skill_dir.iterdir()):
        if entry.name not in ALLOWED_ENTRIES and not entry.name.startswith('.'):
            report('WARN', name, 'W03', '非常规条目: %s(约定条目为 %s)' % (entry.name, sorted(ALLOWED_ENTRIES)))

    # E09 评估用例集
    if not (skill_dir / 'evals' / 'cases.md').exists():
        report('ERROR', name, 'E09', '缺少 evals/cases.md(合入必须带评估用例,见 docs/evaluation.md)')

    # E06 内部相对链接有效性(双基准:文件所在目录 + 仓库根)
    for md in sorted(skill_dir.rglob('*.md')):
        for m in _LINK_RE.finditer(md.read_text(encoding='utf-8')):
            target = m.group(1).split('#')[0].split('?')[0].strip()
            if not target or re.match(r'^[a-z]+:', target):
                continue
            cands = [md.parent / target] if os.path.isabs(target) else [md.parent / target, ROOT / target]
            if not any(c.exists() for c in cands):
                report('ERROR', name, 'E06', '%s 引用了不存在的文件: %s' % (md.relative_to(ROOT), target))

    # W05 死内容:references/assets 顶层文件从未被引用
    # (evals/ 除外——评估用例由 docs/evaluation.md 流程引用,非 agent 运行时内容)
    md_blob = '\n'.join(p.read_text(encoding='utf-8') for p in skill_dir.rglob('*.md'))
    for sub in ('references', 'assets'):
        d = skill_dir / sub
        if d.exists():
            for f in d.iterdir():
                rel = '%s/%s' % (sub, f.name)
                if f.is_file() and f.suffix in ('.md', '.py', '.sh', '.yaml') and rel not in md_blob and f.name not in md_blob:
                    report('WARN', name, 'W05', '%s 未被 skill 内任何 md 引用(死内容?)' % rel)

    # E07 脚本语法 + W06 可执行位
    for sh in sorted(skill_dir.rglob('*.sh')):
        r = subprocess.run(['bash', '-n', str(sh)], capture_output=True, text=True)
        if r.returncode != 0:
            report('ERROR', name, 'E07', '%s bash -n 失败: %s' % (sh.name, r.stderr.strip()[:120]))
        if not os.access(sh, os.X_OK):
            report('WARN', name, 'W06', '%s 缺少可执行位(chmod +x)' % sh.name)
    for py in sorted(skill_dir.rglob('*.py')):
        r = subprocess.run([sys.executable, '-m', 'py_compile', str(py)], capture_output=True, text=True)
        if r.returncode != 0:
            report('ERROR', name, 'E07', '%s py_compile 失败: %s' % (py.name, r.stderr.strip()[:120]))


def walk_repo_md():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        for fn in filenames:
            if fn.endswith('.md'):
                yield pathlib.Path(dirpath) / fn


def check_internal_links():
    """仓库级 md(README/docs/AGENTS 等)的内部链接校验,双基准解析。"""
    for md in walk_repo_md():
        for lineno, line in enumerate(md.read_text(encoding='utf-8').splitlines(), 1):
            for lm in _LINK_RE.finditer(line):
                raw = lm.group(1)
                target = raw.split('#')[0].split('?')[0].strip()
                if not target or re.match(r'^[a-z]+:', target):
                    continue
                cands = [pathlib.Path(target)] if os.path.isabs(target) else [md.parent / target, ROOT / target]
                if not any(c.exists() for c in cands):
                    report('ERROR', 'links', 'E06', '%s:%d 链接失效 %s' % (md.relative_to(ROOT), lineno, raw))


def get_self_slug():
    """本仓库的 owner/repo(从 git remote 解析),用于跳过指向自身的链接。"""
    r = subprocess.run(['git', 'remote', 'get-url', 'origin'], cwd=str(ROOT),
                       capture_output=True, text=True)
    m = re.search(r'github\.com[/:]([^/\s]+/[^/\s]+?)(?:\.git)?\s*$', r.stdout.strip())
    return m.group(1) if m else None


def is_google_url(url):
    """按主机名识别仓库约定免做可达性检查的 Google 链接。"""
    hostname = urllib.parse.urlsplit(url).hostname or ''
    return hostname == 'google.com' or hostname.endswith('.google.com')


def check_links():
    """外链可达性:HEAD 请求;401/403/405/429 视为可达(鉴权墙/限流≠烂链);
    占位符、本仓库自身链接与 Google 主域/子域跳过。豁免不代表内容正确,
    引用语义仍需人工确认;本仓库自身匿名访问必 404 时检查无意义。"""
    self_slug = get_self_slug()
    urls = set()
    for md in walk_repo_md():
        text = md.read_text(encoding='utf-8')
        for m in URL_RE.finditer(text):
            u = m.group(0).rstrip('.,;:!?')
            if '<' in u or '>' in u:
                continue  # 完整占位符,如 https://x.com/<handle>
            if m.end() < len(text) and text[m.end()] == '<':
                continue  # 占位符截断出的前缀,如 .../img/<b64> 提取出的前缀
            if self_slug and self_slug in u:
                continue  # 指向本仓库自身(README 绝对链接/badge),随仓库可见
            if is_google_url(u):
                continue  # 仓库约定:Google 主域/子域免做可达性检查
            urls.add(u)
    print('--check-links: %d 个外部 URL 待检' % len(urls))
    for i, url in enumerate(sorted(urls), 1):
        req = urllib.request.Request(url, method='HEAD', headers={
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) validate-skills/1.0',
        })
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                status = resp.status
        except urllib.error.HTTPError as e:
            status = e.code
        except Exception as e:
            report('ERROR', 'links', 'E10', '%s 不可达: %s: %s' % (url, type(e).__name__, str(e)[:80]))
            continue
        if status < 400 or status in (401, 403, 405, 429):
            print('  ok   (%d/%d) %s %s' % (i, len(urls), status, url))
        else:
            report('ERROR', 'links', 'E10', '%s 返回 HTTP %s' % (url, status))


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass

    ap = argparse.ArgumentParser()
    ap.add_argument('--check-links', action='store_true', help='追加外链可达性检查(需网络)')
    ap.add_argument('--strict', action='store_true', help='警告也视为失败')
    args = ap.parse_args()

    skills = discover_skills()
    if not skills:
        report('ERROR', 'repo', 'E00', '仓库内未发现任何 skill(含 SKILL.md 的目录)')
    for s in skills:
        check_skill(s)
    check_internal_links()
    if args.check_links:
        check_links()

    n_e, n_w = len(issues['ERROR']), len(issues['WARN'])
    print('\n== 汇总: %d 个 skill | %d ERROR | %d WARN ==' % (len(skills), n_e, n_w))
    sys.exit(1 if n_e or (args.strict and n_w) else 0)


if __name__ == '__main__':
    main()
