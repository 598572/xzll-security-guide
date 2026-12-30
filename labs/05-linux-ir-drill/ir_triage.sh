#!/usr/bin/env bash
# ==============================================================================
# Linux 服务器失陷应急 30 分钟快速体检脚本（蓝队只读排查，零侵入）
# 覆盖：隐藏/已删进程、异常监听端口、Web目录可疑文件与时间戳篡改、
#       Java JVM 参数、定时任务、SSH 公钥、可疑 SUID 与 ld.so.preload
# ==============================================================================
set -u

WEB_ROOT="${1:-/var/www/app}"
ALERTS=0

ok()   { printf "  [ OK ] %s\n" "$1"; }
warn() { printf "  [WARN] %s\n" "$1"; ALERTS=$((ALERTS + 1)); }

echo "=== Linux 应急响应快速体检报告 (Host: $(hostname) | $(date '+%F %T')) ==="

echo "[1/7] 检查 /tmp 或 /dev/shm 运行进程及二进制已删除 (deleted) 进程"
SUSP_PROC=$(ps -eo pid,user,cmd --no-headers | grep -E '/tmp/|/dev/shm/|demo-miner-sim' | grep -v grep || true)
DEL_EXE=$(ls -l /proc/[0-9]*/exe 2>/dev/null | grep '(deleted)' || true)
if [ -n "$SUSP_PROC" ] || [ -n "$DEL_EXE" ]; then
  [ -n "$SUSP_PROC" ] && warn "发现临时目录/疑似挖矿进程: $(echo "$SUSP_PROC" | head -n 1 | xargs)"
  [ -n "$DEL_EXE" ]   && warn "发现二进制已删除的驻留进程: $(echo "$DEL_EXE" | head -n 1 | xargs)"
else
  ok "未发现临时目录异常进程或已删除二进制进程"
fi

echo "[2/7] 检查非预期监听端口 (排除 80/443/8080)"
if command -v ss >/dev/null 2>&1; then
  ODD_PORTS=$(ss -tlnp 2>/dev/null | awk 'NR>1 {print $4, $6}' | grep -vE ':(80|443|8080) ' || true)
else
  ODD_PORTS=""
  for hexp in $(awk 'NR>1 && $4=="0A" {split($2,a,":"); print a[2]}' /proc/net/tcp /proc/net/tcp6 2>/dev/null | sort -u); do
    p=$((16#$hexp))
    if [ "$p" -ne 80 ] && [ "$p" -ne 443 ] && [ "$p" -ne 8080 ]; then
      ODD_PORTS="${ODD_PORTS} TCP:${p}"
    fi
  done
  ODD_PORTS=$(echo "$ODD_PORTS" | xargs)
fi
if [ -n "$ODD_PORTS" ]; then
  warn "发现非常规监听端口: $ODD_PORTS"
else
  ok "未发现异常监听端口"
fi

echo "[3/7] 检查 Web 目录 ($WEB_ROOT) 可疑脚本特征与时间戳伪造 (ctime != mtime)"
if [ -d "$WEB_ROOT" ]; then
  HITS=$(grep -rnE 'Runtime\.getRuntime|ProcessBuilder|eval\(|base64_decode|IR_DRILL_MARKER' "$WEB_ROOT" 2>/dev/null || true)
  [ -n "$HITS" ] && warn "命中可疑 WebShell 特征文件: $(echo "$HITS" | cut -d: -f1 | sort -u | tr '\n' ' ')"
  TS_DIFF=""
  while IFS= read -r f; do
    mt=$(stat -c '%Y' "$f")
    ct=$(stat -c '%Z' "$f")
    diff=$((ct - mt))
    if [ "$diff" -gt 86400 ]; then
      TS_DIFF="$TS_DIFF $f(mtime=$(stat -c '%y' "$f" | cut -d' ' -f1),ctime=$(stat -c '%z' "$f" | cut -d' ' -f1))"
    fi
  done < <(find "$WEB_ROOT" -type f \( -name '*.jsp' -o -name '*.php' -o -name '*.jspx' \) 2>/dev/null)
  [ -n "$TS_DIFF" ] && warn "发现时间戳疑似倒改文件:$TS_DIFF"
  [ -z "$HITS" ] && [ -z "$TS_DIFF" ] && ok "Web 目录未命中特征与时间戳异常"
else
  ok "Web 目录 $WEB_ROOT 不存在（跳过）"
fi

echo "[4/7] 检查 Java 进程与可疑 -javaagent / Attach 参数"
if command -v jps >/dev/null 2>&1; then
  JAVA_PROCS=$(jps -lv 2>/dev/null | grep -v 'jdk.jcmd' || true)
  AGENT_HIT=$(echo "$JAVA_PROCS" | grep -iE 'javaagent|agentlib' || true)
  if [ -n "$AGENT_HIT" ]; then
    warn "Java 进程携带 Agent 参数，请核对是否白名单监控: $(echo "$AGENT_HIT" | head -n 1)"
  elif [ -n "$JAVA_PROCS" ]; then
    ok "发现 Java 进程 ($(echo "$JAVA_PROCS" | wc -l | tr -d ' ') 个)，未见非法 javaagent 参数"
  else
    ok "当前无运行中的 Java 进程"
  fi
fi

echo "[5/7] 检查定时任务 (/etc/cron.d 与 /etc/crontab)"
CRON_HITS=$(grep -rnE 'curl|wget|/tmp/|base64|bash -i|IR_DRILL' /etc/cron.d /etc/crontab /var/spool/cron 2>/dev/null || true)
if [ -n "$CRON_HITS" ]; then
  warn "发现可疑定时任务条目: $(echo "$CRON_HITS" | head -n 1)"
else
  ok "定时任务未发现明显异常指令"
fi

echo "[6/7] 检查 SSH authorized_keys 未知公钥"
AUTH_KEYS=$(grep -nE 'DEMO_IR_DRILL|rogue@' /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys 2>/dev/null || true)
if [ -n "$AUTH_KEYS" ]; then
  warn "发现未授权 SSH 公钥记录: $(echo "$AUTH_KEYS" | head -n 1)"
else
  ok "SSH authorized_keys 未见可疑记录"
fi

echo "[7/7] 检查非常规路径 SUID 文件与 /etc/ld.so.preload 劫持"
SUID_HITS=$(find /tmp /var/tmp /dev/shm -perm -4000 -type f 2>/dev/null || true)
PRELOAD=$(test -s /etc/ld.so.preload && cat /etc/ld.so.preload || true)
if [ -n "$SUID_HITS" ] || [ -n "$PRELOAD" ]; then
  [ -n "$SUID_HITS" ] && warn "临时目录发现可疑 SUID 文件: $SUID_HITS"
  [ -n "$PRELOAD" ]   && warn "/etc/ld.so.preload 非空: $PRELOAD"
else
  ok "未发现临时目录 SUID 或动态库预加载劫持"
fi

echo "=== 体检结论: 共检出 ${ALERTS} 项高危线索，请按 SOP 逐项留证与清除 ==="
