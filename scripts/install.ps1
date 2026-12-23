param([switch]$DryRun, [switch]$ForceConfig)
$ErrorActionPreference = "Stop"
$Options = @("-B", (Join-Path $PSScriptRoot "agent_config.py"), "install")
if ($DryRun) { $Options += "--dry-run" }
if ($ForceConfig) { $Options += "--force-config" }
if (Get-Command py -ErrorAction SilentlyContinue) {
  & py -3 @Options
} else {
  & python @Options
}
exit $LASTEXITCODE
