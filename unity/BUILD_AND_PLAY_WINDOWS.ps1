[CmdletBinding()]
param(
    [string]$UnityEditor,
    [string]$ProjectPath,
    [string]$OutputRoot,
    [switch]$SmokeTest,
    [switch]$SkipPlay,
    [switch]$CheckOnly
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
function Need([bool]$Condition, [string]$Message) { if (-not $Condition) { throw $Message } }
function Q([string]$Value) {
    # Windows paths cannot contain a double quote. Always quote the native argument.
    Need (-not $Value.Contains('"')) 'Unexpected quote in a process argument.'
    return '"' + ($Value -replace '(\\+)$','$1$1') + '"'
}
function Run-Native([string]$Exe, [string[]]$Arguments, [string]$WorkingDirectory) {
    $line = ($Arguments | ForEach-Object { Q $_ }) -join ' '
    $process = Start-Process -FilePath $Exe -ArgumentList $line -WorkingDirectory $WorkingDirectory -Wait -PassThru
    return $process.ExitCode
}
try {
    if ([string]::IsNullOrWhiteSpace($ProjectPath)) {
        # Windows PowerShell 5.1 may evaluate the param default before PSScriptRoot is populated.
        $ProjectPath = $PSScriptRoot
        if ([string]::IsNullOrWhiteSpace($ProjectPath)) {
            $scriptFile = $MyInvocation.MyCommand.Path
            Need (-not [string]::IsNullOrWhiteSpace($scriptFile)) 'Cannot determine project folder. Pass -ProjectPath explicitly.'
            $ProjectPath = Split-Path -Parent $scriptFile
        }
    }
    Need (-not [string]::IsNullOrWhiteSpace($ProjectPath)) 'Project path is empty.'
    $project = (Resolve-Path -LiteralPath $ProjectPath).Path
    $version = '6000.0.60f1'
    Need (Test-Path -LiteralPath (Join-Path $project 'ProjectSettings\ProjectVersion.txt')) 'Extract the full WORLD159 U18 Unity project archive first.'
    Need ((Get-Content -LiteralPath (Join-Path $project 'ProjectSettings\ProjectVersion.txt') -Raw) -match ('(?m)^m_EditorVersion:\s*' + [regex]::Escape($version) + '\s*$')) 'Unexpected Unity project version.'
    Need (Test-Path -LiteralPath (Join-Path $project 'qa\u17-staged-project.json')) 'Verified original assets are missing. The Git-only checkout cannot be built.'
    Need (Test-Path -LiteralPath (Join-Path $project 'qa\u18-package.json')) 'U18 package manifest missing.'
    if ([string]::IsNullOrWhiteSpace($UnityEditor)) {
        $candidates = @()
        if ($env:UNITY_EDITOR_PATH) { $candidates += $env:UNITY_EDITOR_PATH }
        if ($env:ProgramFiles) { $candidates += (Join-Path $env:ProgramFiles "Unity\Hub\Editor\$version\Editor\Unity.exe") }
        $UnityEditor = $candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    }
    if ([string]::IsNullOrWhiteSpace($UnityEditor)) {
        throw "Unity $version is not installed at the standard location. Install Unity Hub + this Editor version, activate your own license in Hub, then rerun. Custom location: -UnityEditor 'C:\path\to\Unity.exe'."
    }
    Need (Test-Path -LiteralPath $UnityEditor -PathType Leaf) 'Unity Editor executable not found.'
    $UnityEditor = (Resolve-Path -LiteralPath $UnityEditor).Path
    Write-Host "WORLD159 U18 | Unity Editor: $UnityEditor"
    Write-Host "Project: $project"
    if ($CheckOnly) { Write-Host 'U18 preflight passed. This does not verify Unity activation or gameplay.'; exit 0 }
    if ([string]::IsNullOrWhiteSpace($OutputRoot)) {
        $tag = (Get-Date -Format 'yyyyMMdd_HHmmss') + '_' + ([guid]::NewGuid().ToString('N').Substring(0,6))
        $OutputRoot = Join-Path (Split-Path -Parent $project) "WORLD159_U18_$tag"
    }
    $OutputRoot = [System.IO.Path]::GetFullPath($OutputRoot).TrimEnd('\')
    Need (-not $OutputRoot.Equals($project,[StringComparison]::OrdinalIgnoreCase) -and -not $OutputRoot.StartsWith($project+'\',[StringComparison]::OrdinalIgnoreCase)) 'Output must be outside the project.'
    Need (-not (Test-Path -LiteralPath $OutputRoot)) 'Output root already exists. Select a new directory to avoid overwriting.'
    $null = New-Item -ItemType Directory -Path $OutputRoot
    $logs = Join-Path $OutputRoot 'QA'
    $null = New-Item -ItemType Directory -Path $logs
    $exe = Join-Path $OutputRoot 'Player\WORLD159-U18.exe'
    $editorLog = Join-Path $logs 'unity-build.log'
    Write-Host "Building from original source; first import and build can take a while."
    Write-Host "Build log: $editorLog"
    $argsUnity = @('-batchmode','-quit','-projectPath',$project,'-buildTarget','StandaloneWindows64','-executeMethod','World159.Editor.World159U18WindowsBuild.BatchBuild','-world159Output',$exe,'-logFile',$editorLog)
    $code = Run-Native $UnityEditor $argsUnity $project
    $reportPath = Join-Path $project 'qa\u18-windows-build.json'
    if (Test-Path -LiteralPath $reportPath) { Copy-Item -LiteralPath $reportPath -Destination (Join-Path $logs 'u18-windows-build.json') }
    Need ($code -eq 0) "Unity exited with code $code. Check $editorLog for compilation/import/license/build errors."
    Need (Test-Path -LiteralPath $reportPath) 'Unity did not write a build result.'
    $report = Get-Content -LiteralPath $reportPath -Raw | ConvertFrom-Json
    Need ($report.status -eq 'WINDOWS_PLAYER_BUILT' -and $report.playerBuildSucceeded -eq $true -and $report.sceneAssemblyVerified -eq $true -and $report.enabledScenes -eq 51) "Unity did not confirm a complete Windows player. Inspect $reportPath."
    Need (([System.IO.Path]::GetFullPath($report.output)).Equals($exe,[StringComparison]::OrdinalIgnoreCase)) 'Build result does not match this run.'
    Need (Test-Path -LiteralPath $exe -PathType Leaf) 'Built executable not found.'
    Need (Test-Path -LiteralPath (Join-Path (Split-Path -Parent $exe) 'WORLD159-U18_Data') -PathType Container) 'Player data folder missing.'
    Need (Test-Path -LiteralPath (Join-Path (Split-Path -Parent $exe) 'UnityPlayer.dll') -PathType Leaf) 'UnityPlayer.dll missing.'
    Write-Host "Windows development player built: $exe"
    if ($SmokeTest) {
        $smoke = Join-Path $logs 'RenderedSmoke'
        $null = New-Item -ItemType Directory -Path $smoke
        Write-Host 'Running a real rendered startup smoke test (this is not an automated driving test).'
        $code = Run-Native $exe @('--world159-u18-smoke',$smoke,'-screen-fullscreen','0','-screen-width','1280','-screen-height','720','-logFile',(Join-Path $logs 'player-smoke.log')) (Split-Path -Parent $exe)
        Need ($code -eq 0) "Rendered startup smoke test failed. Player exit code: $code."
        $smokeReport = Join-Path $smoke 'render-smoke.json'
        Need (Test-Path -LiteralPath $smokeReport) 'Actual startup smoke report missing.'
        $r = Get-Content -LiteralPath $smokeReport -Raw | ConvertFrom-Json
        Need ($r.completed -eq $true -and $r.firstPlayableRendered -eq $true -and $r.screenshotSaved -eq $true -and $r.editor -eq $false) 'Smoke test did not confirm actual player rendering.'
        Need (Test-Path -LiteralPath (Join-Path $smoke 'first-playable.png') -PathType Leaf) 'Actual screenshot missing.'
        Write-Host "Rendered startup: $($r.firstPlayableRenderSeconds) Unity seconds. Evidence: $smoke"
    }
    if (-not $SkipPlay) {
        Write-Host 'Launching WORLD159. Use F9 for an actual 30-second FPS measurement.'
        Start-Process -FilePath $exe -WorkingDirectory (Split-Path -Parent $exe) -ArgumentList ('-logFile ' + (Q (Join-Path $logs 'player.log')))
    }
    Write-Host "Keep the entire Player folder together. QA evidence: $logs"
    exit 0
} catch {
    Write-Host ('ERROR: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host ('Location: ' + $_.InvocationInfo.PositionMessage)
    exit 1
}
