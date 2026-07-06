# 批量出片 —— OpenMontage 竖屏产品卡一键批量渲染
#
# 用法（在 OpenMontage 目录里）：
#   右键此文件 →「使用 PowerShell 运行」            # 渲染所有 xzy-*.json
#   或命令行： .\批量出片.ps1                        # 同上
#   .\批量出片.ps1 -Filter "蟹-*"                     # 只渲染文件名以 蟹- 开头的
#   .\批量出片.ps1 -Composition Explainer            # 换成多镜头字卡合成
#
# 工作流：往 remotion-composer\public\demo-props\ 里放 JSON（每份=一条片），跑本脚本即可。
# 成片输出到 renders\，文件名和 JSON 同名。

param(
    [string]$Composition = "ProductRevealVertical",   # 竖屏产品卡；横屏用 ProductReveal，多镜头用 Explainer
    [string]$Filter      = "xzy-*",                   # 匹配哪些 JSON（不含 .json 后缀的通配）
    [string]$PropsSubdir = "public\demo-props",
    [string]$OutSubdir   = "renders"
)

$ErrorActionPreference = "Stop"
$Root     = $PSScriptRoot
$Composer = Join-Path $Root "remotion-composer"
$PropsDir = Join-Path $Composer $PropsSubdir
$OutDir   = Join-Path $Root $OutSubdir

if (-not (Test-Path (Join-Path $Composer "node_modules"))) {
    Write-Host "缺少依赖，请先在 remotion-composer 里跑一次 npm install --ignore-scripts" -ForegroundColor Red
    exit 1
}
if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir | Out-Null }

$jobs = Get-ChildItem -Path $PropsDir -Filter "$Filter.json" | Sort-Object Name
if ($jobs.Count -eq 0) {
    Write-Host "在 $PropsDir 里没找到匹配 $Filter.json 的文件。" -ForegroundColor Yellow
    exit 0
}

Write-Host "合成模板：$Composition ，共 $($jobs.Count) 条待渲染`n" -ForegroundColor Cyan
$sw = [System.Diagnostics.Stopwatch]::StartNew()
$ok = 0; $fail = @()

Push-Location $Composer
try {
    foreach ($j in $jobs) {
        $name = [System.IO.Path]::GetFileNameWithoutExtension($j.Name)
        $out  = Join-Path $OutDir "$name.mp4"
        Write-Host "→ 渲染 $name ..." -ForegroundColor White
        & npx remotion render src/index.tsx $Composition $out --props $j.FullName --codec h264
        if ($LASTEXITCODE -eq 0 -and (Test-Path $out)) {
            $ok++; Write-Host "  完成 $out" -ForegroundColor Green
        } else {
            $fail += $name; Write-Host "  失败 $name" -ForegroundColor Red
        }
    }
} finally {
    Pop-Location
}

$sw.Stop()
Write-Host "`n————————————————————" -ForegroundColor Cyan
Write-Host "成功 $ok 条，失败 $($fail.Count) 条，用时 $([math]::Round($sw.Elapsed.TotalSeconds,1)) 秒" -ForegroundColor Cyan
if ($fail.Count) { Write-Host "失败清单：$($fail -join ', ')" -ForegroundColor Red }
Write-Host "输出目录：$OutDir" -ForegroundColor Cyan
