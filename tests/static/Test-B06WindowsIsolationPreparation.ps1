# Static and fictional PowerShell tests. Never invoke OS firewall cmdlets.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$adapter = Join-Path $root 'scripts/B06WindowsFirewallAdapter.psm1'
$watchdog = Join-Path $root 'scripts/B06WindowsIsolationWatchdog.ps1'
$count = 0
function Assert-Case([bool]$Condition,[string]$Name) {
    if (-not $Condition) { throw "FAIL $Name" }
    $script:count++
    Write-Output "PASS $Name"
}
foreach ($path in @($adapter,$watchdog)) {
    $tokens=$null; $errors=$null
    $ast=[System.Management.Automation.Language.Parser]::ParseFile($path,[ref]$tokens,[ref]$errors)
    Assert-Case ($errors.Count -eq 0) "AST $([IO.Path]::GetFileName($path))"
    $commands=@($ast.FindAll({param($n) $n -is [System.Management.Automation.Language.CommandAst]},$true))
    $danger=@($commands|Where-Object {$_.GetCommandName() -match '(^|\\)(New|Remove|Set)-NetFirewall'})
    foreach ($cmd in $danger) {
        $parent=$cmd.Parent
        while ($null -ne $parent -and $parent -isnot [System.Management.Automation.Language.FunctionDefinitionAst]) { $parent=$parent.Parent }
        Assert-Case ($null -ne $parent -and $parent.Name -in @('New-B06LocalRule','Remove-B06ConfirmedLocalRule') -and $parent.Body.EndBlock.Statements[0].Extent.Text -eq 'Assert-B06LiveDisabled') "guarded $($cmd.GetCommandName())"
    }
    Assert-Case (@($commands|Where-Object {$_.GetCommandName() -match 'Register-ScheduledTask|New-Service|Invoke-Expression|Start-Process|Set-NetFirewallProfile'}).Count -eq 0) "no install or general dispatch $([IO.Path]::GetFileName($path))"
}
Import-Module $adapter -Force
try {
    $exported=@((Get-Module B06WindowsFirewallAdapter).ExportedFunctions.Keys)
    Assert-Case ($exported.Count -eq 5 -and 'New-B06LocalRule' -notin $exported -and 'Remove-B06ConfirmedLocalRule' -notin $exported) 'no exported live mutators'
    $status=Get-B06AdapterStatus
    Assert-Case (-not $status.LiveExecutionAuthorized -and -not $status.IndependentRecoveryArmed) 'adapter locked'
    $session='a'*32
    $docker=Get-B06RuleSpecification -Session $session -Kind docker
    $wsl=Get-B06RuleSpecification -Session $session -Kind wsl
    Assert-Case ($docker.Parameters.Program -ceq 'C:\Program Files\Docker\Docker\resources\com.docker.backend.exe' -and $docker.Parameters.PolicyStore -eq 'PersistentStore' -and $docker.Parameters.Direction -eq 'Outbound' -and $docker.Parameters.Action -eq 'Block') 'fixed docker scope'
    Assert-Case ($wsl.Parameters.VMCreatorId -eq '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -and $wsl.Parameters.PolicyStore -eq 'PersistentStore' -and $wsl.Parameters.Action -eq 'Block') 'fixed WSL scope'
    $rejected=$false;try {Get-B06RuleSpecification -Session '*' -Kind docker|Out-Null} catch {$rejected=$true}
    Assert-Case $rejected 'wildcard session refused'
    $fingerprint=Get-B06Fingerprint 'fictional canonical filter observation'
    $confirmed=@{Name=$docker.Name;Store='PersistentStore';InstanceId='fixture-id';Fingerprint=$fingerprint;Phase='confirmed'}
    $observed=$confirmed.Clone();$observed.Phase='observed'
    Assert-Case (Test-B06ConfirmedOwnership -Session $session -Kind docker -Confirmed $confirmed -Observed $observed) 'exact confirmed identity'
    Assert-Case (-not (Test-B06ConfirmedOwnership -Session $session -Kind docker -Confirmed $observed -Observed $observed)) 'observation is not confirmation'
    foreach ($change in @(@{InstanceId='foreign'},@{Fingerprint=('b'*64)},@{Name=$wsl.Name},@{Store='ActiveStore'},@{Phase='intent'},@{Extra='unknown'})) {
        $other=$observed.Clone();foreach($key in $change.Keys){$other[$key]=$change[$key]}
        Assert-Case (-not (Test-B06ConfirmedOwnership -Session $session -Kind docker -Confirmed $confirmed -Observed $other)) "ownership mismatch $($change.Keys -join ',')"
    }
    $base=@{StartedTick=1000L;NowTick=1001L;Frequency=1000L;EpochMatches=$true;Controller='alive';BaselineMatches=$true;AmbiguousOperation=$false;ExclusiveOwner=$true}
    Assert-Case ((Get-B06WatchdogDecision @base).Decision -eq 'observe') 'healthy controller'
    foreach ($case in @(@{Change=@{NowTick=601000L};Expected='recover_confirmed'},@{Change=@{Controller='lost'};Expected='recover_confirmed'},@{Change=@{EpochMatches=$false};Expected='local_operator'},@{Change=@{NowTick=999L};Expected='local_operator'},@{Change=@{Controller='unknown'};Expected='local_operator'},@{Change=@{BaselineMatches=$false};Expected='local_operator'},@{Change=@{AmbiguousOperation=$true};Expected='local_operator'},@{Change=@{ExclusiveOwner=$false};Expected='local_operator'})) {
        $args2=$base.Clone();foreach($key in $case.Change.Keys){$args2[$key]=$case.Change[$key]}
        $result=Get-B06WatchdogDecision @args2
        Assert-Case ($result.Decision -eq $case.Expected -and -not $result.ExecutionAuthorized -and -not $result.RestorationVerified) "watchdog decision $($case.Change.Keys -join ',')"
    }
    # Check installed cmdlet argument names only; no firewall cmdlet is invoked.
    foreach ($spec in @($docker,$wsl)) {
        $commandName = if ($spec.Kind -eq 'docker') { 'New-NetFirewallRule' } else { 'New-NetFirewallHyperVRule' }
        $cmd = Get-Command $commandName -Module NetSecurity -ErrorAction Stop
        Assert-Case (@($spec.Parameters.Keys | Where-Object { -not $cmd.Parameters.ContainsKey($_) }).Count -eq 0) "installed parameter names $commandName"
    }
    $watchStatus=& $watchdog -StatusOnly | ConvertFrom-Json
    Assert-Case (-not $watchStatus.LiveExecutionAuthorized -and -not $watchStatus.Armed -and -not $watchStatus.ProtectedJournalIntegrated -and $watchStatus.DeadlineSeconds -eq 600) 'watchdog status locked'
    $refused=$false;try { & $watchdog | Out-Null } catch { $refused=$_.Exception.Message -match 'execution is disabled' }
    Assert-Case $refused 'watchdog default refuses before operations'
} finally {Remove-Module B06WindowsFirewallAdapter -ErrorAction SilentlyContinue}
Write-Output "STATIC_FICTIONAL_PASS=$count"
