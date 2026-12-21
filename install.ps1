[CmdletBinding()]
param(
    [string]$Target = (Get-Location).Path,
    [switch]$Claude,
    [switch]$DryRun,
    [switch]$Force,
    [switch]$SkipSuperpowers,
    [switch]$Help
)
$ErrorActionPreference = 'Stop'
$options = @('--target', $Target)
if ($Claude) { $options += '--claude' }
if ($DryRun) { $options += '--dry-run' }
if ($Force) { $options += '--force' }
if ($Help) { $options += '--help' }
$names = if ($env:OS -eq 'Windows_NT') { 'py', 'python', 'python3' } else { 'python3', 'python', 'py' }
$names += 15..6 | ForEach-Object { "python3.$_" }
$probe = 'import sys; sys.exit(not ((3, 6) <= sys.version_info < (4,)))'
foreach ($name in $names) {
    $exe = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$exe) { continue }
    $prefix = @()
    if ($name -eq 'py') { $prefix = @('-3') }
    try {
        & $exe.Source @prefix -I -B -c $probe *> $null
        if ($LASTEXITCODE -ne 0) { continue }
    } catch { continue }
    $previous = $env:HARNESS_PYTHON
    try {
        $env:HARNESS_PYTHON = (@($name) + $prefix) -join ' '
        & $exe.Source @prefix -B (Join-Path $PSScriptRoot 'install.py') @options
        exit $LASTEXITCODE
    } finally {
        $env:HARNESS_PYTHON = $previous
    }
}
[Console]::Error.WriteLine('Python 3.6+ required. Install Python 3 from https://www.python.org/downloads/ and add it to PATH. Reopen the terminal and retry.')
exit 2
