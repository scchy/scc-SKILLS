#!/usr/bin/env bash
# 领域周期调研 —— crontab 无头触发入口（如每周六 23:00）
# 手动测试: bash run.sh
#
# 可配置项（环境变量，均有默认值）:
#   RESEARCH_PROJECT_DIR  调研产物所在项目目录（领域档案 research/domains/ 也在其中）
#   RESEARCH_DOMAIN       领域 slug（对应 research/domains/<slug>.md），默认 ai-hardware
#   RESEARCH_LOG_TAG      日志文件标签，默认取领域 slug
#   AGENT_BIN             agent CLI，默认 claude（claude -p 无头调用）
#
# crontab 示例:
#   0 23 * * 6 RESEARCH_PROJECT_DIR=/path/to/proj RESEARCH_DOMAIN=ai-hardware \
#     bash /path/to/domain-research-weekly/scripts/run.sh
#
# 权限说明: --dangerously-skip-permissions 仅为无人值守定时任务使用，
#           须由用户在会话中明确确认后启用（沿用 2026-08-24 的确认）。
set -u
export HOME="${HOME:-/home/scc}"
export PATH="$HOME/.npm-global/bin:$HOME/.nvm/versions/node/v22.22.1/bin:/usr/local/bin:/usr/bin:/bin"

PROJECT_DIR="${RESEARCH_PROJECT_DIR:-/media/scc/sccDisk/ai_add_everything}"
DOMAIN="${RESEARCH_DOMAIN:-ai-hardware}"
AGENT_BIN="${AGENT_BIN:-claude}"
LOG_TAG="${RESEARCH_LOG_TAG:-domain-research-$DOMAIN}"
LOG_DIR="$HOME/.claude/logs"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/$LOG_TAG-$(date +%Y%m).log"

cd "$PROJECT_DIR" || { echo "$(date '+%F %T') cd $PROJECT_DIR failed" >> "$LOG"; exit 1; }

{
  echo ""
  echo "===== $(date '+%F %T') $DOMAIN weekly research run start ====="
  "$AGENT_BIN" -p "/domain-research-weekly $DOMAIN" --dangerously-skip-permissions
  rc=$?
  echo "===== $(date '+%F %T') $DOMAIN weekly research run end (exit=$rc) ====="
} >> "$LOG" 2>&1
