<#
.SYNOPSIS
    Blue-Green Zero-Downtime Traffic Switcher Script for Windows PowerShell
.EXAMPLE
    .\switch-traffic.ps1 -TargetVersion green
#>

param (
    [Parameter(Mandatory=$true)]
    [ValidateSet("blue", "green")]
    [string]$TargetVersion
)

$Namespace = "notes-prod"
$ServiceName = "notes-production-service"
$Deployment = "notes-app-$TargetVersion"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "🚀 Initiating Blue-Green Traffic Switch to: [$TargetVersion]" -ForegroundColor Cyan
Write-Host "=========================================================="

# Check deployment readiness
Write-Host "🔍 Verifying target deployment health ($Deployment)..."
$ready = kubectl get deployment $Deployment -n $Namespace -o jsonpath='{.status.readyReplicas}'
$desired = kubectl get deployment $Deployment -n $Namespace -o jsonpath='{.spec.replicas}'

if ([int]$ready -lt [int]$desired -or [int]$ready -eq 0) {
    Write-Host "❌ Target deployment is not ready ($ready/$desired pods ready). Aborting switch." -ForegroundColor Red
    exit 1
}

Write-Host "✅ Target deployment is ready ($ready/$desired pods)." -ForegroundColor Green

# Patch service
Write-Host "🔄 Switching traffic by patching Service selector to version=$TargetVersion..."
$patchJson = '{"spec":{"selector":{"version":"' + $TargetVersion + '"}}}'
kubectl patch service $ServiceName -n $Namespace -p $patchJson

Write-Host "🎉 Traffic Switch Successful! Service $ServiceName is now routing to [$TargetVersion]." -ForegroundColor Green
