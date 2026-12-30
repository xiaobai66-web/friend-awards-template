$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:TMPDIR='.'
$env:TEMP='.'
$env:TMP='.'
g++ -pipe -O3 -std=c++17 -c -o cup.o cup.cpp
if($LASTEXITCODE -ne 0){throw 'compile failed'}
g++ -static -shared -o cup.dll cup.o
if($LASTEXITCODE -ne 0){throw 'build failed'}
