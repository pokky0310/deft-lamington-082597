$ErrorActionPreference = 'Stop'
$script = (Resolve-Path 'unity/BUILD_AND_PLAY_WINDOWS.ps1').Path
$tokens=$null; $errors=$null
$null=[System.Management.Automation.Language.Parser]::ParseFile($script,[ref]$tokens,[ref]$errors)
if($errors.Count -ne 0){$errors | Format-List | Out-String | Write-Host;throw 'PowerShell parser errors'}
$tmp=Join-Path $env:RUNNER_TEMP ('U18 launcher preflight '+[guid]::NewGuid().ToString('N'))
$project=Join-Path $tmp 'Mock project with spaces'
$null=New-Item -ItemType Directory (Join-Path $project 'ProjectSettings') -Force
$null=New-Item -ItemType Directory (Join-Path $project 'qa') -Force
Set-Content (Join-Path $project 'ProjectSettings/ProjectVersion.txt') 'm_EditorVersion: 6000.0.60f1'
Set-Content (Join-Path $project 'qa/u17-staged-project.json') '{}'
Set-Content (Join-Path $project 'qa/u18-package.json') '{}'
# A stock Windows executable is supplied ONLY to check detection paths; it is never invoked.
$mock=Join-Path $env:windir 'System32\cmd.exe'
function Run-Test([bool]$ShouldSucceed,[string[]]$ArgsForScript){
 & powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File $script @ArgsForScript
 if(($LASTEXITCODE -eq 0) -ne $ShouldSucceed){throw "Unexpected preflight exit status $LASTEXITCODE"}
}
Run-Test $true @('-ProjectPath',$project,'-UnityEditor',$mock,'-CheckOnly')
# Test the actual extracted-folder invocation, not only explicit parameters.
$copied=Join-Path $project 'BUILD_AND_PLAY_WINDOWS.ps1'
Copy-Item -LiteralPath $script -Destination $copied
$cmd=Join-Path $project 'BUILD_AND_PLAY_WINDOWS.cmd'
Copy-Item -LiteralPath (Resolve-Path 'unity/BUILD_AND_PLAY_WINDOWS.cmd').Path -Destination $cmd
Push-Location $tmp
try {
    & powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File $copied -UnityEditor $mock -CheckOnly
    if($LASTEXITCODE -ne 0){throw 'Default script directory discovery failed'}
    & $cmd -UnityEditor $mock -CheckOnly
    if($LASTEXITCODE -ne 0){throw 'Actual CMD launcher preflight failed'}
} finally { Pop-Location }

Run-Test $false @('-ProjectPath',$project,'-UnityEditor',(Join-Path $tmp 'not-installed.exe'),'-CheckOnly')
Run-Test $false @('-ProjectPath',$project,'-UnityEditor',$mock,'-OutputRoot',$project,'-SkipPlay')
$existing=Join-Path $tmp 'Existing output';$null=New-Item -ItemType Directory $existing;Set-Content (Join-Path $existing 'preserve.txt') 'preserve'
Run-Test $false @('-ProjectPath',$project,'-UnityEditor',$mock,'-OutputRoot',$existing,'-SkipPlay')
if((Get-Content (Join-Path $existing 'preserve.txt')) -ne 'preserve'){throw 'Existing output changed'}
Set-Content (Join-Path $project 'ProjectSettings/ProjectVersion.txt') 'm_EditorVersion: 6000.0.1f1'
Run-Test $false @('-ProjectPath',$project,'-UnityEditor',$mock,'-CheckOnly')
Write-Host 'WORLD159_U18_WINDOWS_LAUNCHER_QA_PASS PowerShell syntax, spaces, required Unity path, version, output protection; mock preflight only, no Editor or player run.'

exit 0
