#!/usr/bin/env python3
"""run_evals.py — AI 辅助静态审查(Google Agent Skills 入库检查的第三道:AI-assisted checklist)

对每个 skill:把 SKILL.md + evals/cases.md 喂给 GLM,按 rubric 打 5 个维度的分
(0-5),结果追加到 <skill>/evals/RESULTS.md。低于门槛 exit 1(CI 卡质量)。

适配本仓库的类型分目录布局:skill 发现是递归的(如 study/process-study-materials)。

注意边界:本脚本是**静态审查**,不执行 skill 的真实任务;四象限(准确率×效率)
A/B 实测需要带工具的 agent 环境,按 docs/evaluation.md 在本地/agent 会话跑,
结果人工回填 RESULTS.md 的「四象限实测」小节。

配置(环境变量,CI 里来自 GitHub Secrets):
  GLM_API_KEY   必填
  GLM_BASE_URL  选填,按端点自动选协议并决定计费池:
                 https://open.bigmodel.cn/api/paas/v4      → OpenAI 协议,吃 API 按量余额
                 https://open.bigmodel.cn/api/anthropic    → Anthropic 协议,吃 GLM Coding Plan 套餐额度
  GLM_MODEL     选填,默认 glm-5.3-flash(设为空字符串等同未设置;
                 Anthropic 端点若报模型不存在,可换成 claude-* 映射名再试)

用法:
  python scripts/run_evals.py             # 审查全部 skill(未变更的自动跳过)
  python scripts/run_evals.py --only process-study-materials
  python scripts/run_evals.py --force     # 跳过"未变更"检查,强制审查
  python scripts/run_evals.py --dry-run   # 不调 API,打印将发送的 prompt
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {'.git', '__pycache__', '.venv', 'node_modules', 'competition'}
DEFAULT_BASE = 'https://open.bigmodel.cn/api/paas/v4'
DEFAULT_MODEL = 'glm-5.3-flash'
DIMENSIONS = ['trigger_quality', 'clarity', 'structure', 'config_external', 'case_coverage']
PASS_AVG, MIN_DIM = 3.5, 2.0  # 加权均分门槛 / 任一维度下限

SYSTEM_PROMPT = """你是一名严格的 agent skill 评审员(参考 Google Agent Skills 的入库审查)。
对给定的 SKILL.md 与评估用例集按 rubric 打分,只输出一个 JSON 对象,不要输出其他文字。

Rubric(每项 0-5,允许 0.5 步进;0=严重缺失,3=及格,5=优秀):
- trigger_quality: frontmatter description 是否写清"做什么+何时触发"、中英触发词充分、能可靠触发
- clarity: 指令是否清晰可执行(祈使句、解释为什么、示例胜过规则、无堆砌的 MUST/NEVER)
- structure: 渐进披露是否合理(正文精炼只放流程与决策,细节下沉 references/assets;<500 行)
- config_external: 用户/环境可变量(路径/源列表/凭证/内部 ID)是否外置,未硬编码进 skill
- case_coverage: evals/cases.md 用例是否覆盖核心场景、含反例与可判定 rubric

输出 JSON 结构:
{"scores": {"trigger_quality": x, "clarity": x, "structure": x, "config_external": x, "case_coverage": x},
 "issues": ["按严重度排序的问题清单,每条一句话,可空"],
 "suggestions": ["具体可执行的改进建议,可空"],
 "quadrant_note": "结合审查对 docs/evaluation.md 四象限预判的一句话修正或确认"}"""


def discover_skills():
    """递归发现 skill,返回相对 ROOT 的 POSIX 路径(如 study/process-study-materials)。"""
    skills = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        if 'SKILL.md' in filenames:
            skills.append(pathlib.Path(dirpath).relative_to(ROOT).as_posix())
    return sorted(skills)


def call_glm(api_key, base_url, model, user_prompt, dry_run=False):
    """双协议:URL 含 /anthropic 走 Anthropic Messages(吃 Coding Plan 套餐额度),
    否则走 OpenAI chat/completions(吃按量余额)。429/5xx 退避重试 2 次。"""
    if dry_run:
        print('--- DRY-RUN prompt (%d chars), model=%s, protocol=%s ---' % (
            len(user_prompt), model, 'anthropic' if '/anthropic' in base_url else 'openai'))
        print(user_prompt[:2000] + ('\n...[截断]' if len(user_prompt) > 2000 else ''))
        return '{"scores": {"trigger_quality": 0, "clarity": 0, "structure": 0, "config_external": 0, "case_coverage": 0}, "issues": ["dry-run"], "suggestions": [], "quadrant_note": "dry-run"}'
    use_anthropic = '/anthropic' in base_url
    # GLM 5.x 为思考型模型:不显式关思考会把 max_tokens 烧在思考块上,正文为空
    common = {'model': model, 'max_tokens': 8000, 'temperature': 0.1,
              'thinking': {'type': 'disabled'}}
    if use_anthropic:
        url = base_url.rstrip('/') + '/v1/messages'
        headers = {'x-api-key': api_key, 'anthropic-version': '2023-06-01',
                   'Content-Type': 'application/json'}
        body = json.dumps(dict(common, system=SYSTEM_PROMPT,
                               messages=[{'role': 'user', 'content': user_prompt}]),
                          ensure_ascii=False).encode('utf-8')
    else:
        url = base_url.rstrip('/') + '/chat/completions'
        headers = {'Authorization': 'Bearer ' + api_key, 'Content-Type': 'application/json'}
        body = json.dumps(dict(common, messages=[
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_prompt},
        ]), ensure_ascii=False).encode('utf-8')
    for attempt in range(3):
        req = urllib.request.Request(url, data=body, method='POST', headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            if use_anthropic:
                text = ''.join(b.get('text', '') for b in data.get('content', [])
                               if b.get('type') == 'text')
                if not text.strip():
                    blocks = [(b.get('type'), b.get('thinking', '')[:60] if isinstance(b.get('thinking'), str) else '')
                              for b in data.get('content', [])]
                    sys.exit('模型返回空正文(stop_reason=%s, blocks=%s)——'
                             '多为思考块耗尽 max_tokens 或模型未输出,可检查 GLM_MODEL 或重试' % (data.get('stop_reason'), blocks))
                return text
            return data['choices'][0]['message']['content']
        except urllib.error.HTTPError as e:
            detail = e.read().decode('utf-8', 'replace')[:300]
            if '1113' in detail or '余额不足' in detail:
                sys.exit('API 错误: 账户余额不足或无可用资源包(code 1113)——请到 open.bigmodel.cn 充值,'
                         '或把 GLM_BASE_URL 换成 https://open.bigmodel.cn/api/anthropic 走 Coding Plan 套餐额度;'
                         '该错误重试无效,已直接退出')
            if 'model' in detail.lower() and 'not' in detail.lower() and use_anthropic:
                sys.exit('模型不存在: %s\n提示: Anthropic 端点部分场景需用 claude-* 映射名,'
                         '请把 GLM_MODEL 换成如 claude-sonnet-4-5 后重试' % detail)
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            sys.exit('API 错误 HTTP %s: %s\n'
                     '提示: 若 401 检查 GLM_API_KEY;base_url 需为 paas/v4(OpenAI 协议)或 api/anthropic(Anthropic 协议)' % (e.code, detail))
        except Exception as e:
            sys.exit('API 调用失败: %s: %s\n提示: 检查 GLM_BASE_URL 是否可达' % (type(e).__name__, e))


def parse_json(text):
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        sys.exit('模型未返回 JSON,原文片段: %s' % text[:300])
    return json.loads(m.group(0))


def write_results(skill, model, scores, issues_, suggestions, quadrant_note, passed):
    path = ROOT / skill / 'evals' / 'RESULTS.md'
    today = datetime.date.today().isoformat()
    lines = [
        '## %s · AI 辅助静态审查(%s) · model=%s · %s' % (
            today, 'CI' if os.environ.get('CI') else '本地', model, '✅ PASS' if passed else '❌ FAIL'),
        '',
        '| 维度 | 得分 |', '| --- | --- |',
    ] + ['| %s | %s |' % (d, scores.get(d, '-')) for d in DIMENSIONS]
    avg = sum(scores.get(d, 0) for d in DIMENSIONS) / len(DIMENSIONS)
    lines += ['| **加权均分** | **%.2f**(门槛 %s,任一维度 <%s 即 FAIL) |' % (avg, PASS_AVG, MIN_DIM), '']
    if issues_:
        lines += ['**问题**:'] + ['- %s' % i for i in issues_]
    if suggestions:
        lines += ['**建议**:'] + ['- %s' % s for s in suggestions]
    if quadrant_note:
        lines += ['**四象限预判修正**: %s' % quadrant_note]
    lines += ['']
    header = ('# 评估结果(%s)\n\n> 静态审查由 `scripts/run_evals.py` 生成;'
              '四象限 A/B 实测按 docs/evaluation.md 在 agent 会话跑后人工回填。\n' % skill)
    existing = path.read_text(encoding='utf-8') if path.exists() else header
    path.write_text(existing.rstrip('\n') + '\n\n' + '\n'.join(lines), encoding='utf-8')
    print('已写入 %s' % path.relative_to(ROOT))


def should_skip(skill):
    """增量检查:上次静态审查日期 >= skill 内容最后提交日期 → 跳过(省 API 费用)。
    注意两点:RESULTS.md 自身的提交/回填不算 skill 内容变更(用 pathspec 排除);
    只认「AI 辅助静态审查」小节的日期,A/B 实测/升级记录小节不算。"""
    results = ROOT / skill / 'evals' / 'RESULTS.md'
    if not results.exists():
        return False, '尚无 RESULTS.md,需要首评'
    dates = re.findall(r'^## (\d{4}-\d{2}-\d{2}) · AI 辅助静态审查', results.read_text(encoding='utf-8'), re.M)
    if not dates:
        return False, 'RESULTS.md 中无静态审查记录,需要首评'
    last_review = max(dates)
    r = subprocess.run(['git', 'log', '-1', '--format=%cI', '--', skill,
                        ':(exclude)%s/evals/RESULTS.md' % skill],
                       cwd=str(ROOT), capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        return False, '无 git 历史(浅克隆?eval.yml 需 fetch-depth: 0)'
    last_commit = r.stdout.strip()[:10]
    if last_review >= last_commit:
        return True, 'skill 内容自 %s 未变更,上次审查 %s 已覆盖' % (last_commit, last_review)
    return False, 'skill %s 有更新(上次审查 %s)' % (last_commit, last_review)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', help='只审查指定 skill(按相对路径,如 study/process-study-materials;默认全部)')
    ap.add_argument('--force', action='store_true', help='跳过"未变更"检查,强制审查')
    ap.add_argument('--dry-run', action='store_true', help='不调 API,打印 prompt')
    args = ap.parse_args()

    api_key = os.environ.get('GLM_API_KEY')
    base_url = os.environ.get('GLM_BASE_URL') or DEFAULT_BASE
    model = os.environ.get('GLM_MODEL') or DEFAULT_MODEL  # 空字符串(CI 未设 Variable)回退默认
    if not args.dry_run and not api_key:
        sys.exit('缺少 GLM_API_KEY(环境变量 / CI Secret)')

    skills = discover_skills()
    if args.only:
        skills = [s for s in skills if s == args.only or s.endswith('/' + args.only)]
        if not skills:
            sys.exit('未找到 skill: %s' % args.only)

    failures, skipped = [], []
    for name in skills:
        reason = ''
        if not args.force and not args.dry_run:
            skip, reason = should_skip(name)
            if skip:
                print('\n=== 跳过 %s: %s ===' % (name, reason))
                skipped.append(name)
                continue
        print('\n=== 审查 %s' % name + ('(%s)' % reason if reason else '') + ' (model=%s) ===' % model)
        skill_md = (ROOT / name / 'SKILL.md').read_text(encoding='utf-8')
        cases_md = (ROOT / name / 'evals' / 'cases.md').read_text(encoding='utf-8')
        prompt = ('评审以下 agent skill。\n\n'
                  '===== SKILL.md =====\n%s\n\n'
                  '===== evals/cases.md =====\n%s' % (skill_md, cases_md))
        result = parse_json(call_glm(api_key, base_url, model, prompt, args.dry_run))
        scores = {d: float(result.get('scores', {}).get(d, 0)) for d in DIMENSIONS}
        avg = sum(scores.values()) / len(DIMENSIONS)
        passed = avg >= PASS_AVG and min(scores.values()) >= MIN_DIM
        print('得分: %s 均分 %.2f -> %s' % (scores, avg, 'PASS' if passed else 'FAIL'))
        if not args.dry_run:
            write_results(name, model, scores, result.get('issues', []),
                          result.get('suggestions', []), result.get('quadrant_note', ''), passed)
        if not passed:
            failures.append(name)

    print('\n== 汇总: %d 个 skill,审查 %d,跳过 %d %s,FAIL %d 个 %s ==' % (
        len(skills), len(skills) - len(skipped), len(skipped), skipped if skipped else '',
        len(failures), failures if failures else ''))
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
