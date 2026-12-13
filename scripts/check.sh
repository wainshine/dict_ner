#!/usr/bin/env bash
# check.sh — dict_ner 本地门禁（TST-14 / M-P2-2）
#
# 用法:
#   bash scripts/check.sh            # 默认：版本一致 + 产物哈希 + 文档存在 + 全量测试 + CLI 冒烟（约 1-2 分钟）
#   bash scripts/check.sh --quick    # 跳过 unittest，只跑静态检查 + CLI 冒烟
#   bash scripts/check.sh --full     # 追加诊断项（治理漂移 / gate / honest_gate）；现状因已知 P1 退出 1
#
# 退出码: 0 全部通过 / 1 有失败项 / 2 参数错误
# 末行: SUMMARY: ok=N fail=N (mode)
#
# 说明:
#   · 默认不包含 `v3/engine/gate.py`（与 legacy v1.2.x 词典对比，现状预期 FAIL，属词典代差）、
#     `v3/honest_gate.py`（与上一代生产模型 v42 对比，已知 P1：own -0.0047/-0.0043 未修复）与治理仓 check_drift
#     （剩 CONTRACTS/模型 gitignore 存量，见 HANDOVER §2）；它们都在 --full 诊断模式。
#   · 只读：不写任何仓库文件；清单校验用 scripts/gen_artifact_manifests.py --check。
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || { echo "无法进入仓库根: $ROOT" >&2; exit 2; }

MODE="default"
case "${1:-}" in
  "") ;;
  --quick) MODE="quick" ;;
  --full)  MODE="full" ;;
  -h|--help)
    sed -n '2,15p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    exit 0 ;;
  *) echo "参数错误: $1（可用 --quick / --full）" >&2; exit 2 ;;
esac

TMP="$(mktemp -d "${TMPDIR:-/tmp}/dict_ner-check.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

OK=0
FAIL=0
run_check() {  # run_check <名称> <命令...>
  local name="$1"; shift
  if "$@" >"$TMP/out" 2>&1; then
    echo "  ✅ $name"
    OK=$((OK + 1))
  else
    echo "  ❌ $name"
    tail -5 "$TMP/out" | sed 's/^/       /'
    FAIL=$((FAIL + 1))
  fi
}

echo "== dict_ner check.sh（mode=${MODE}）@ $(git rev-parse --short HEAD 2>/dev/null || echo no-git) =="

echo "[1/4] 版本唯一源与文档包"
if [[ -f VERSION ]]; then
  OK=$((OK + 1)); echo "  ✅ VERSION = $(tr -d '[:space:]' < VERSION)"
else
  FAIL=$((FAIL + 1)); echo "  ❌ 缺 VERSION"
fi
run_check "VERSION 与 core.config.SYSTEM_VERSION 一致" \
  python3 -c "
from pathlib import Path
from core.config import SYSTEM_VERSION
want = Path('VERSION').read_text(encoding='utf-8').strip()
got = SYSTEM_VERSION.lstrip('v')
raise SystemExit(0 if want == got else f'VERSION={want} SYSTEM_VERSION={SYSTEM_VERSION}')
"
for f in README.md AGENTS.md HANDOVER.md CHANGELOG.md CONTRACTS.md docs/README.md docs/architecture.md docs/decisions.md docs/artifacts.md; do
  if [[ -f "$f" ]]; then OK=$((OK + 1)); else FAIL=$((FAIL + 1)); echo "  ❌ 缺文档: $f"; fi
done

echo "[2/4] 产物清单与哈希（DAT-11）"
run_check "gen_artifact_manifests --check" python3 scripts/gen_artifact_manifests.py --check

echo "[3/4] 全量测试（TST-01）"
if [[ "$MODE" == "quick" ]]; then
  echo "  ⏭️  --quick：跳过 unittest"
else
  run_check "unittest discover（207 条）" python3 -m unittest discover -s tests/
  grep -E "^Ran |^OK" "$TMP/out" | tail -2 | sed 's/^/       /'
fi

echo "[4/4] CLI 冒烟（TST-05）"
if python3 run.py classify "深圳市南山区华为技术有限公司" >"$TMP/cli.json" 2>"$TMP/cli.err" \
   && python3 -c "
import json, sys
d = json.load(open('$TMP/cli.json', encoding='utf-8'))
sys.exit(0 if d.get('category') == 'ORG' else f\"category={d.get('category')}\")
"; then
  OK=$((OK + 1)); echo "  ✅ run.py classify → ORG"
else
  FAIL=$((FAIL + 1)); echo "  ❌ run.py classify 冒烟失败"; tail -3 "$TMP/cli.err" | sed 's/^/       /'
fi

if [[ "$MODE" == "full" ]]; then
  echo "[full] 诊断项（现状已知 FAIL，见 HANDOVER §4）"
  GOV="/Users/wainshine/newAI/yiAgent"
  if [[ -f "$GOV/scripts/check_drift.py" ]]; then
    if python3 "$GOV/scripts/check_drift.py" --projects dict_ner --quiet >"$TMP/drift" 2>&1; then
      echo "  ✅ check_drift 漂移 0"; OK=$((OK + 1))
    else
      echo "  ⚠️  check_drift 有漂移（CONTRACTS/模型 gitignore 存量）"; tail -4 "$TMP/drift" | sed 's/^/       /'; FAIL=$((FAIL + 1))
    fi
  fi
  if python3 v3/engine/gate.py --n 20000 >"$TMP/gate" 2>&1; then
    echo "  ✅ gate.py"; OK=$((OK + 1))
  else
    echo "  ⚠️  gate.py FAIL（词典代差，预期）"; tail -2 "$TMP/gate" | sed 's/^/       /'; FAIL=$((FAIL + 1))
  fi
  if python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl >"$TMP/honest" 2>&1; then
    echo "  ✅ honest_gate"; OK=$((OK + 1))
  else
    echo "  ⚠️  honest_gate FAIL（vs v42 已知 P1，未修复）"; tail -2 "$TMP/honest" | sed 's/^/       /'; FAIL=$((FAIL + 1))
  fi
fi

echo "SUMMARY: ok=$OK fail=$FAIL (mode=$MODE)"
[[ "$FAIL" -eq 0 ]] && exit 0 || exit 1
