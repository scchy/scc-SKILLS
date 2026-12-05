#!/usr/bin/env bash
# install_skills.sh — scc-SKILLS 一键安装器(仓库级工具,不是 skill)
#
# 用法:
#   bash scripts/install_skills.sh --list                    列出全部可用 skill
#   bash scripts/install_skills.sh <skill> [<skill> ...]     安装指定 skill
#   bash scripts/install_skills.sh --all                     安装全部 skill
#   bash scripts/install_skills.sh --project <skill>         安装到 ./.agents/skills/(项目级)
#   bash scripts/install_skills.sh --dest <path> <skill>     安装到自定义目录
#   bash scripts/install_skills.sh --force <skill>           覆盖已存在的同名 skill
#   bash scripts/install_skills.sh --remove <skill>          从目标目录卸载(显式删除)
#
# 免克隆远程安装(自动浅克隆本仓库后安装):
#   curl -fsSL https://raw.githubusercontent.com/scchy/scc-SKILLS/main/scripts/install_skills.sh |
#     bash -s -- fast-dl-training
#
# 无参数 + 交互终端 → 进入编号选择菜单;无参数 + 管道(如 curl | bash)→ 只列出可用 skill,不做任何改动。
# 仅依赖 bash / git / coreutils。默认用户级 ~/.agents/skills/(对本机所有项目生效)。

set -euo pipefail

REPO_URL="https://github.com/scchy/scc-SKILLS.git"
REPO_PAGE="https://github.com/scchy/scc-SKILLS"

REPO_ROOT=""
TMP_REPO=""
SKILL_PATHS=""

usage() {
  cat <<'EOF'
install_skills.sh — scc-SKILLS 一键安装器

用法:
  bash scripts/install_skills.sh --list                    列出全部可用 skill
  bash scripts/install_skills.sh <skill> [<skill> ...]     安装指定 skill
  bash scripts/install_skills.sh --all                     安装全部 skill
  bash scripts/install_skills.sh --project <skill>         安装到 ./.agents/skills/(项目级)
  bash scripts/install_skills.sh --dest <path> <skill>     安装到自定义目录
  bash scripts/install_skills.sh --force <skill>           覆盖已存在的同名 skill
  bash scripts/install_skills.sh --remove <skill>          从目标目录卸载(显式删除)

免克隆远程安装:
  curl -fsSL https://raw.githubusercontent.com/scchy/scc-SKILLS/main/scripts/install_skills.sh |
    bash -s -- <skill>

默认安装到用户级 ~/.agents/skills/(对本机所有项目生效),项目级用 --project。
安装后按宿主客户端要求 reload 或新建会话。
EOF
}

die() {
  echo "错误: $*" >&2
  exit 1
}

# 定位 skill 仓库:本地运行时用脚本自身位置;管道运行(无本地仓库)时浅克隆到临时目录
resolve_repo() {
  local script_dir="" root=""
  script_dir="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd)" || script_dir=""
  if [ -n "$script_dir" ]; then
    root="$(cd "$script_dir/.." 2>/dev/null && pwd)" || root=""
    if [ -n "$root" ] && ls "$root"/*/*/SKILL.md >/dev/null 2>&1; then
      REPO_ROOT="$root"
      return 0
    fi
  fi
  command -v git >/dev/null 2>&1 \
    || die "未找到本地仓库且缺少 git;请先手动克隆 $REPO_PAGE 再运行 scripts/install_skills.sh"
  TMP_REPO="$(mktemp -d)"
  echo "→ 未检测到本地仓库,浅克隆 $REPO_URL …" >&2
  git clone --depth 1 --quiet "$REPO_URL" "$TMP_REPO/scc-SKILLS" >&2 \
    || die "克隆失败:请检查网络,或手动 clone 后运行 scripts/install_skills.sh"
  REPO_ROOT="$TMP_REPO/scc-SKILLS"
}

cleanup() {
  if [ -n "${TMP_REPO:-}" ]; then
    rm -rf "$TMP_REPO"
  fi
}
trap cleanup EXIT

# 发现全部 skill:<类别>/<skill>/SKILL.md(自动适配新增类别,跳过非 skill 根目录)
discover() {
  local cat_dir skill_dir
  for cat_dir in "$REPO_ROOT"/*/; do
    case "${cat_dir%/}" in
      "$REPO_ROOT/docs" | "$REPO_ROOT/references" | "$REPO_ROOT/scripts" \
        | "$REPO_ROOT/agents-md-templates" | "$REPO_ROOT/competition") continue ;;
    esac
    for skill_dir in "$cat_dir"*/; do
      [ -f "${skill_dir}SKILL.md" ] || continue
      SKILL_PATHS="$SKILL_PATHS ${skill_dir%/}"
    done
  done
  [ -n "$SKILL_PATHS" ] || die "仓库中未发现任何 skill(缺 SKILL.md)"
}

find_skill() {
  local p
  for p in $SKILL_PATHS; do
    if [ "$(basename "$p")" = "$1" ]; then
      echo "$p"
      return 0
    fi
  done
  return 1
}

# 取 frontmatter description 的开头一段作为一行简介(兼容 `>-` 折叠块)
short_desc() {
  awk '
    /^description:/ {
      sub(/^description:[[:space:]]*/, "")
      if ($0 ~ /^>-?[[:space:]]*$/) { fold = 1; next }
      print
      exit
    }
    fold && /^[[:space:]]*[^[:space:]]/ {
      line = $0
      sub(/^[[:space:]]+/, "", line)
      print line
      exit
    }
  ' "$1/SKILL.md" | cut -c 1-64
}

skill_count() {
  set -- $SKILL_PATHS
  echo $#
}

list_skills() {
  local p label
  echo "scc-SKILLS 可用 skill(共 $(skill_count) 个):"
  for p in $SKILL_PATHS; do
    label="$(basename "$(dirname "$p")")/$(basename "$p")"
    printf '  %-38s %s\n' "$label" "$(short_desc "$p")"
  done
  echo
  echo "安装:bash scripts/install_skills.sh <name>(或 curl 管道: bash -s -- <name>)"
}

# 交互选择:仅当无参数且 stdin/stdout 都是终端
interactive_pick() {
  local ans i p pick
  list_skills
  printf '输入编号(可多个,空格分隔;a=全部,直接回车退出): '
  read -r ans || {
    echo
    exit 0
  }
  [ -n "$ans" ] || {
    echo "未选择,已退出。"
    exit 0
  }
  if [ "$ans" = "a" ] || [ "$ans" = "A" ]; then
    ALL=1
    return 0
  fi
  i=0
  for p in $SKILL_PATHS; do
    i=$((i + 1))
    for pick in $ans; do
      if [ "$pick" = "$i" ]; then
        NAMES="$NAMES $(basename "$p")"
      fi
    done
  done
  [ -n "$NAMES" ] || die "无效输入: $ans"
}

install_one() {
  local src="$1" dest="$2" name
  name="$(basename "$src")"
  if [ -d "$dest/$name" ]; then
    if [ "$FORCE" -eq 1 ]; then
      rm -rf "${dest:?}/$name"
      echo "→ 覆盖已存在的 $name"
    else
      echo "跳过 $name(已存在于 $dest;覆盖请加 --force)"
      return 0
    fi
  fi
  mkdir -p "$dest"
  cp -R "$src" "$dest/"
  echo "✓ 已安装 $name → $dest/$name"
}

remove_one() {
  local name="$1" dest="$2"
  case "$name" in
    */* | *..*) die "非法 skill 名: $name" ;;
  esac
  if [ -d "$dest/$name" ]; then
    rm -rf "${dest:?}/$name"
    echo "✓ 已卸载 $dest/$name"
  else
    echo "未安装: $name(在 $dest 中不存在)"
  fi
}

MODE="install"
ALL=0
FORCE=0
SCOPE="user"
DEST=""
NAMES=""

while [ $# -gt 0 ]; do
  case "$1" in
    --list) MODE="list" ;;
    --all) ALL=1 ;;
    --project) SCOPE="project" ;;
    --dest)
      [ $# -ge 2 ] || die "--dest 需要一个路径参数"
      DEST="$2"
      shift
      ;;
    --remove)
      [ $# -ge 2 ] || die "--remove 需要一个 skill 名"
      MODE="remove"
      NAMES="$NAMES $2"
      shift
      ;;
    --force) FORCE=1 ;;
    -h | --help)
      usage
      exit 0
      ;;
    -*) die "未知选项: $1(见 --help)" ;;
    *) NAMES="$NAMES $1" ;;
  esac
  shift
done

if [ -z "$DEST" ]; then
  if [ "$SCOPE" = "project" ]; then
    DEST="./.agents/skills"
  else
    DEST="$HOME/.agents/skills"
  fi
fi

resolve_repo
discover

if [ "$MODE" = "list" ]; then
  list_skills
  exit 0
fi

if [ -z "$NAMES" ] && [ "$ALL" -eq 0 ]; then
  if [ -t 0 ] && [ -t 1 ]; then
    interactive_pick
  else
    echo "提示:通过管道运行且未指定 skill,仅列出可用项(安装请追加 skill 名或 --all,详见 --help)"
    list_skills
    exit 0
  fi
fi

if [ "$MODE" = "remove" ]; then
  for n in $NAMES; do
    remove_one "$n" "$DEST"
  done
  exit 0
fi

if [ "$ALL" -eq 1 ]; then
  for p in $SKILL_PATHS; do
    install_one "$p" "$DEST"
  done
else
  for n in $NAMES; do
    src="$(find_skill "$n")" || die "未找到 skill: $n(用 --list 查看可用项)"
    install_one "$src" "$DEST"
  done
fi

echo
echo "完成。下一步:"
echo "  1) reload 或新建 Agent 会话,让宿主客户端发现新 skill"
echo "  2) 用一句话触发,例如:诊断我的 PyTorch 训练为什么 epoch 这么慢,先测基线"
echo "  3) 浏览全部 skill:bash scripts/install_skills.sh --list  |  $REPO_PAGE"
