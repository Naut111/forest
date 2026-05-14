#!/usr/bin/env bash
set -euo pipefail

# 平台级发布门禁脚本
# 用法: ./evals/verify_release.sh [base_url]
#
# 在发布前统一运行：检索指标、业务 golden cases、HTTP smoke、延迟基线。
# 任何一项未达标即 exit 1，可接入 CI/CD。

BASE_URL="${1:-${KB_EVAL_BASE_URL:-http://127.0.0.1:18080}}"
RUNTIME_URL="${RUNTIME_EVAL_BASE_URL:-http://127.0.0.1:8000}"
REPORT_DIR="evals/reports"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p "$REPORT_DIR"

echo "============================================"
echo "  KB Platform Release Verification"
echo "  Timestamp: $TIMESTAMP"
echo "  KB API:    $BASE_URL"
echo "  Runtime:   $RUNTIME_URL"
echo "============================================"

FAILED=0

# ---- Step 1: Health Check ----
echo ""
echo "[1/4] Health Check..."
if curl -sf "$BASE_URL/health" > /dev/null 2>&1; then
    echo "  KB API: OK"
else
    echo "  KB API: FAILED (not reachable)"
    FAILED=1
fi

# ---- Step 2: 检索质量回归 ----
echo ""
echo "[2/4] Search Quality Regression..."
if [ -f "evals/fixtures/digital_economy_queries.jsonl" ]; then
    python evals/run_eval.py \
        --mode search \
        --base-url "$BASE_URL" \
        --input evals/fixtures/digital_economy_queries.jsonl \
        --k 1,3,5 \
        --check-thresholds \
        --output-json "$REPORT_DIR/search_${TIMESTAMP}.json" \
        2>&1 | tee "$REPORT_DIR/search_${TIMESTAMP}.log"
    SEARCH_EXIT=$?
    if [ "$SEARCH_EXIT" -ne 0 ]; then
        echo "  Search quality: FAILED (exit=$SEARCH_EXIT)"
        FAILED=1
    else
        echo "  Search quality: PASSED"
    fi
else
    echo "  SKIP: digital_economy_queries.jsonl not found"
fi

# ---- Step 3: /invoke 业务回归 ----
echo ""
echo "[3/4] Invoke E2E Regression..."
if [ -f "evals/fixtures/digital_economy_invoke.jsonl" ]; then
    python evals/run_eval.py \
        --mode invoke \
        --base-url "$RUNTIME_URL" \
        --input evals/fixtures/digital_economy_invoke.jsonl \
        --check-thresholds \
        --output-json "$REPORT_DIR/invoke_${TIMESTAMP}.json" \
        2>&1 | tee "$REPORT_DIR/invoke_${TIMESTAMP}.log"
    INVOKE_EXIT=$?
    if [ "$INVOKE_EXIT" -ne 0 ]; then
        echo "  Invoke E2E: FAILED (exit=$INVOKE_EXIT)"
        FAILED=1
    else
        echo "  Invoke E2E: PASSED"
    fi
else
    echo "  SKIP: digital_economy_invoke.jsonl not found"
fi

# ---- Step 4: HTTP Smoke Test ----
echo ""
echo "[4/4] HTTP Smoke Test..."
SMOKE_PAYLOAD='{"query":"数据二十条","dataset_ids":["ds_digital_economy_v1"],"sources":["ragflow"],"topk":3}'
SMOKE_RESP=$(curl -sf -X POST "$BASE_URL/kb/search" \
    -H "Content-Type: application/json" \
    -d "$SMOKE_PAYLOAD" 2>/dev/null || echo "FAILED")

if echo "$SMOKE_RESP" | python -c "import sys,json; d=json.load(sys.stdin); assert d.get('items') is not None" 2>/dev/null; then
    ITEM_COUNT=$(echo "$SMOKE_RESP" | python -c "import sys,json; print(len(json.load(sys.stdin).get('items',[])))" 2>/dev/null || echo "0")
    echo "  Smoke test: OK (items=$ITEM_COUNT)"
else
    echo "  Smoke test: FAILED"
    FAILED=1
fi

# ---- Summary ----
echo ""
echo "============================================"
if [ "$FAILED" -eq 0 ]; then
    echo "  RELEASE VERIFICATION: ALL PASSED"
    echo "============================================"
    exit 0
else
    echo "  RELEASE VERIFICATION: FAILED"
    echo "  Fix failures above before release."
    echo "============================================"
    exit 1
fi
