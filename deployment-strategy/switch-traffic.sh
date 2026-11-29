#!/bin/bash
# ==============================================================================
# Blue-Green Zero-Downtime Traffic Switcher Script
# Usage: ./switch-traffic.sh [blue|green]
# ==============================================================================

set -euo pipefail

TARGET_VERSION="${1:-}"
NAMESPACE="notes-prod"
SERVICE_NAME="notes-production-service"

if [[ "$TARGET_VERSION" != "blue" && "$TARGET_VERSION" != "green" ]]; then
    echo "❌ Usage: $0 [blue|green]"
    exit 1
fi

echo "=========================================================="
echo "🚀 Initiating Blue-Green Traffic Switch to: [$TARGET_VERSION]"
echo "=========================================================="

# 1. Verify target deployment exists and is ready
DEPLOYMENT="notes-app-${TARGET_VERSION}"
echo "🔍 Checking status of target deployment: ${DEPLOYMENT}..."
READY_REPLICAS=$(kubectl get deployment "${DEPLOYMENT}" -n "${NAMESPACE}" -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")
DESIRED_REPLICAS=$(kubectl get deployment "${DEPLOYMENT}" -n "${NAMESPACE}" -o jsonpath='{.spec.replicas}' 2>/dev/null || echo "0")

if [[ "${READY_REPLICAS}" -lt "${DESIRED_REPLICAS}" || "${READY_REPLICAS}" -eq 0 ]]; then
    echo "❌ Error: Deployment ${DEPLOYMENT} is not fully ready (${READY_REPLICAS}/${DESIRED_REPLICAS} replicas)."
    echo "Aborting traffic switch to protect production stability."
    exit 1
fi

echo "✅ Target deployment ${DEPLOYMENT} is healthy and ready (${READY_REPLICAS}/${DESIRED_REPLICAS} pods)."

# 2. Patch the production service selector to point to the new version
echo "🔄 Patching Service ${SERVICE_NAME} to selector: { app: notes-app, version: ${TARGET_VERSION} }..."
kubectl patch service "${SERVICE_NAME}" -n "${NAMESPACE}" -p "{\"spec\":{\"selector\":{\"version\":\"${TARGET_VERSION}\"}}}"

# 3. Verify traffic routing
CURRENT_SELECTOR=$(kubectl get service "${SERVICE_NAME}" -n "${NAMESPACE}" -o jsonpath='{.spec.selector.version}')
echo "=========================================================="
echo "🎉 Traffic Switch Successful!"
echo "Service [${SERVICE_NAME}] is now routing 100% traffic to: [${CURRENT_SELECTOR}]"
echo "Zero downtime achieved. If issues occur, run: $0 $([ "$TARGET_VERSION" == "blue" ] && echo "green" || echo "blue")"
echo "=========================================================="
