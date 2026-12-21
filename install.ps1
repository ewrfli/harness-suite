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
$runner = if ($IsWindows -or $env:OS -eq 'Windows_NT') { 'python' } else { 'python3' }
$options = @('--target', $Target)
if ($Claude) { $options += '--claude' }
if ($DryRun) { $options += '--dry-run' }
if ($Force) { $options += '--force' }
if ($Help) { $options += '--help' }
& $runner -B (Join-Path $PSScriptRoot 'install.py') @options
exit $LASTEXITCODE
