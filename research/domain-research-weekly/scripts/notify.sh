#!/usr/bin/env bash
# 调研群通知脚本 —— 走独立通知机器人（消息权限专用 app，凭证与群无关）
# 用法: notify.sh "消息文本" [chat_id]
#   chat_id 缺省用凭证文件里的 DEFAULT_CHAT_ID
#   凭证文件优先级: $NOTIFY_ENV > $NOTIFY_ENV_FILE > ~/.config/aix/notify-bot.env
#                 （文件需含 BOT_ID / BOT_SECRET / DEFAULT_CHAT_ID，权限 600）
set -u
ENV_FILE="${NOTIFY_ENV:-${NOTIFY_ENV_FILE:-$HOME/.config/aix/notify-bot.env}}"
[ -f "$ENV_FILE" ] || { echo "缺少 $ENV_FILE（可用 NOTIFY_ENV 指定其他凭证文件）"; exit 1; }
source "$ENV_FILE"
TEXT="${1:?用法: notify.sh \"文本\" [chat_id]}"
CHAT="${2:-$DEFAULT_CHAT_ID}"
TOKEN=$(curl -s -X POST "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal" \
  -H "Content-Type: application/json" \
  -d "{\"app_id\":\"$BOT_ID\",\"app_secret\":\"$BOT_SECRET\"}" |
  python3 -c "import json,sys;print(json.load(sys.stdin).get('tenant_access_token',''))")
[ -z "$TOKEN" ] && { echo "token 获取失败"; exit 1; }
python3 - "$TEXT" "$CHAT" "$TOKEN" <<'PYEOF'
import json, sys, urllib.request
text, chat, tok = sys.argv[1], sys.argv[2], sys.argv[3]
req = urllib.request.Request(
    "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id",
    data=json.dumps({"receive_id": chat, "msg_type": "text",
                     "content": json.dumps({"text": text}, ensure_ascii=False)}).encode(),
    headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
try:
    r = json.load(urllib.request.urlopen(req))
    print("SEND OK" if r.get("code") == 0 else f"FAIL {r.get('code')}: {str(r.get('msg'))[:120]}")
    sys.exit(0 if r.get("code") == 0 else 1)
except Exception as e:
    print("FAIL", e); sys.exit(1)
PYEOF
