param(
    [Parameter(Mandatory=$true)][ValidateSet('年度鸽王','年度恋爱脑','年度酒桌战神','年度熬夜王','年度赖床王','年度摸鱼大师')][string]$奖项,
    [Parameter(Mandatory=$true)][string]$订单号,
    [Parameter(Mandatory=$true)][string]$头像,
    [Parameter(Mandatory=$true)][string]$昵称,
    [Parameter(Mandatory=$true)][string]$感言,
    [string]$配音
)

$ErrorActionPreference = 'Stop'
$engine = Split-Path -Parent $MyInvocation.MyCommand.Path
$base = Split-Path -Parent $engine
Set-Location -LiteralPath $base

if (-not (Test-Path -LiteralPath $头像 -PathType Leaf)) {
    throw "找不到头像文件：$头像"
}

& python -X utf8 -B (Join-Path $engine '创建视频订单.py') $奖项 $订单号 $头像 $昵称 $感言
if ($LASTEXITCODE -ne 0) { throw '新订单创建失败，原订单没有被覆盖' }

$order = Join-Path $base "接单\$订单号\订单.json"
if ($配音) {
    if (-not (Test-Path -LiteralPath $配音 -PathType Leaf)) {
        throw "找不到配音文件：$配音"
    }
    $voiceDest = Join-Path (Split-Path -Parent $order) '配音.wav'
    & ffmpeg -hide_banner -loglevel error -y -i $配音 -ar 48000 -ac 2 $voiceDest
    if ($LASTEXITCODE -ne 0) { throw '配音转换失败，请使用常见音频格式' }
    $orderData = Get-Content -LiteralPath $order -Raw | ConvertFrom-Json
    $orderData.颁奖录音 = '配音.wav'
    $orderData | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $order -Encoding UTF8
}
& python -X utf8 -B (Join-Path $engine '渲染颁奖视频.py') $order "${订单号}_v01"
if ($LASTEXITCODE -ne 0) { throw '视频渲染失败，请保留订单目录和终端错误信息' }

Write-Host "完成：$base\$奖项\${订单号}_v01"

