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
    if ($path -eq $adapter) {
        foreach ($name in @('Assert-B06ProtectedJournalItem','Get-B06ProtectedJournalDirectory','Read-B06ProtectedJournalFile','Write-B06ImmutableJournalFile','Read-B06ProtectedCustodyKey','Write-B06CheckpointPair','Confirm-B06IndependentCheckpointAdvance','Invoke-B06AnchoredTransition','Enter-B06SharedRecoveryMutex','Invoke-B06JournaledRecovery')) {
            $fn=@($ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq $name},$true))
            Assert-Case ($fn.Count -eq 1 -and $fn[0].Body.EndBlock.Statements[0].Extent.Text -eq 'Assert-B06LiveDisabled') "guarded $name"
        }
    }
    Assert-Case (@($commands|Where-Object {$_.GetCommandName() -match 'Register-ScheduledTask|New-Service|Invoke-Expression|Start-Process|Set-NetFirewallProfile'}).Count -eq 0) "no install or general dispatch $([IO.Path]::GetFileName($path))"
}
Import-Module $adapter -Force
try {
    $exported=@((Get-Module B06WindowsFirewallAdapter).ExportedFunctions.Keys)
    Assert-Case ($exported.Count -eq 14 -and 'New-B06LocalRule' -notin $exported -and 'Remove-B06ConfirmedLocalRule' -notin $exported) 'no exported live mutators'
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

    $key=[byte[]](1..32)
    $planHash='c'*64; $baseline='d'*64; $epoch='e'*64
    function Make-JournalFixture($events) {
        $raw=[ordered]@{schema=1;session=$session;plan=$planHash;baseline=$baseline;epoch=$epoch;started=1000;frequency=1000;events=@($events)} | ConvertTo-Json -Depth 8 -Compress
        $bytes=[Text.Encoding]::UTF8.GetBytes($raw)
        return @{Payload=$bytes;Key=$key;Mac=(Get-B06JournalMac -Key $key -Payload $bytes);ExpectedHead=(Get-B06Fingerprint $raw);ExpectedSession=$session;ExpectedPlan=$planHash;ExpectedBaseline=$baseline}
    }
    function Assert-JournalRefused($fixture,[string]$case) {
        $refused=$false
        try {Read-B06JournalSnapshot @fixture|Out-Null} catch {$refused=$true}
        Assert-Case $refused $case
    }
    $wslConfirmed=@{Name=$wsl.Name;Store='PersistentStore';InstanceId='fixture-wsl';Fingerprint=('f'*64);Phase='confirmed'}
    $wslObserved=$wslConfirmed.Clone();$wslObserved.Phase='observed'
    $events=@(@{seq=1;kind='docker';phase='intent';tick=1001;identity=$null},@{seq=2;kind='docker';phase='confirmed';tick=1002;identity=$confirmed},@{seq=3;kind='wsl';phase='intent';tick=1003;identity=$null},@{seq=4;kind='wsl';phase='confirmed';tick=1004;identity=$wslConfirmed})
    $fixture=Make-JournalFixture $events
    $snapshot=Read-B06JournalSnapshot @fixture
    Assert-Case ($snapshot.Count -eq 4 -and -not $snapshot.ExecutionAuthorized -and -not $snapshot.CustodyVerified) 'authenticated fixture journal replay'
    $reviewArgs=@{Snapshot=$snapshot;Observed=@{docker=$observed;wsl=$wslObserved};CurrentBaseline=$baseline;CurrentEpoch=$epoch;NowTick=1005}
    $review=Get-B06JournalRecoveryPlan @reviewArgs
    Assert-Case (($review.Candidates -join ',') -ceq 'wsl,docker' -and -not $review.ExecutionAuthorized) 'journal recovery reverse order'
    foreach($change in @(@{Mac=('0'*64)},@{ExpectedHead=('0'*64)},@{ExpectedPlan=('0'*64)},@{ExpectedSession=('b'*32)},@{ExpectedBaseline=('0'*64)},@{Key=[byte[]](2..33)})) {
        $bad=$fixture.Clone();foreach($k in $change.Keys){$bad[$k]=$change[$k]};Assert-JournalRefused $bad "journal binding $($change.Keys -join ',')"
    }
    $old=Make-JournalFixture @($events[0]);$old.ExpectedHead=$fixture.ExpectedHead
    Assert-JournalRefused $old 'valid older journal rejected by expected head'
    $bad=$fixture.Clone();$bad.Payload=[byte[]]$fixture.Payload.Clone();$bad.Payload[5]=$bad.Payload[5] -bxor 1
    Assert-JournalRefused $bad 'modified journal bytes rejected'
    $badEvent=$events[0].Clone();$badEvent.identity=$confirmed
    Assert-JournalRefused (Make-JournalFixture @($badEvent)) 'intent cannot attest ownership'
    Assert-JournalRefused (Make-JournalFixture @($events[1])) 'sequence gap rejected'
    $badEvent=$events[0].Clone();$badEvent.tick=999
    Assert-JournalRefused (Make-JournalFixture @($badEvent)) 'clock regression rejected'
    $badEvent=$events[1].Clone();$badEvent.phase='removed'
    Assert-JournalRefused (Make-JournalFixture @($events[0],$badEvent)) 'illegal transition rejected'
    $partialFixture=Make-JournalFixture @($events[0]);$partial=Read-B06JournalSnapshot @partialFixture
    $partialArgs=$reviewArgs.Clone();$partialArgs.Snapshot=$partial;$partialArgs.Observed=@{docker=$observed}
    $r=Get-B06JournalRecoveryPlan @partialArgs
    Assert-Case ($r.LocalOperatorRequired -and $r.Candidates.Count -eq 0) 'uncertain intent not recoverable automatically'
    foreach($change in @(@{CurrentBaseline=('0'*64)},@{CurrentEpoch=('0'*64)},@{NowTick=999},@{Observed=@{docker=$observed}},@{Observed=@{docker=$observed;wsl=$wslObserved;foreign=$observed}})) {
        $bad=$reviewArgs.Clone();foreach($k in $change.Keys){$bad[$k]=$change[$k]};$r=Get-B06JournalRecoveryPlan @bad
        Assert-Case ($r.LocalOperatorRequired -and $r.Candidates.Count -eq 0) "recovery refuses $($change.Keys -join ',')"
    }
    $transition=New-B06JournalTransition -InputSnapshot $fixture -CurrentEpoch $epoch -Kind wsl -Phase remove_intent -Tick 601000 -Identity $wslConfirmed
    Assert-Case ($transition.Count -eq 5 -and $transition.PreviousHead -ceq $fixture.ExpectedHead -and $transition.Head -cne $fixture.ExpectedHead -and -not $transition.PersistenceVerified) 'next journal generation bound to prior head'
    $next=$fixture.Clone();$next.Payload=$transition.Payload;$next.Mac=$transition.Mac;$next.ExpectedHead=$transition.Head
    $nextSnapshot=Read-B06JournalSnapshot @next
    $nextArgs=$reviewArgs.Clone();$nextArgs.Snapshot=$nextSnapshot;$nextArgs.NowTick=601001
    $r=Get-B06JournalRecoveryPlan @nextArgs
    Assert-Case ($r.LocalOperatorRequired -and $r.Candidates.Count -eq 0) 'unconfirmed removal not retried'
    foreach($case in @(@{Phase='confirmed';Tick=1002;Kind='docker';CurrentEpoch=$epoch},@{Phase='remove_intent';Tick=1005;Kind='docker';CurrentEpoch=('0'*64)})) {
        $refused=$false;try{New-B06JournalTransition -InputSnapshot $fixture -Identity $confirmed @case|Out-Null}catch{$refused=$true}
        Assert-Case $refused 'invalid journal generation refused'
    }
    $late=$events[0].Clone();$late.tick=601000
    Assert-JournalRefused (Make-JournalFixture @($late)) 'journal creation deadline enforced'
    $cpKey=[byte[]](33..64)
    function Make-CheckpointFixture($journal,$generation,$previous) {
        $raw=[ordered]@{schema=1;session=$session;plan=$planHash;baseline=$baseline;epoch=$epoch;generation=$generation;journalHead=$journal.ExpectedHead;journalMac=$journal.Mac;previousCheckpoint=$previous}|ConvertTo-Json -Compress
        $payload=[Text.Encoding]::UTF8.GetBytes($raw)
        return @{Journal=$journal;CheckpointKey=$cpKey;CheckpointPayload=$payload;CheckpointMac=(Get-B06CheckpointMac -Key $cpKey -Payload $payload);ExpectedCheckpointHead=(Get-B06Fingerprint $raw)}
    }
    function Assert-CheckpointRefused($candidate,[string]$case) {
        $refused=$false;try{Read-B06Checkpoint @candidate|Out-Null}catch{$refused=$true}
        Assert-Case $refused $case
    }
    $cp=Make-CheckpointFixture $fixture 4 ('1'*64)
    $cpView=Read-B06Checkpoint @cp
    Assert-Case ($cpView.Generation -eq 4 -and -not $cpView.IndependentCustodyVerified -and -not $cpView.ExecutionAuthorized) 'checkpoint authenticated but nonauthorizing'
    foreach($change in @(@{CheckpointMac=('0'*64)},@{ExpectedCheckpointHead=('0'*64)},@{CheckpointKey=$key},@{CheckpointKey=[byte[]](64..33)},@{Journal=$partialFixture})) {
        $bad=$cp.Clone();foreach($k in $change.Keys){$bad[$k]=$change[$k]};Assert-CheckpointRefused $bad "checkpoint refuses $($change.Keys -join ',')"
    }
    Assert-CheckpointRefused (Make-CheckpointFixture $fixture 3 ('1'*64)) 'checkpoint count mismatch'
    Assert-CheckpointRefused (Make-CheckpointFixture $fixture 4 ('0'*64)) 'checkpoint predecessor missing'
    $cpNext=New-B06CheckpointTransition -InputCheckpoint $cp -CurrentEpoch $epoch -Kind wsl -Phase remove_intent -Tick 601000 -Identity $wslConfirmed
    Assert-Case ($cpNext.Generation -eq 5 -and $cpNext.PreviousCheckpoint -ceq $cp.ExpectedCheckpointHead -and -not $cpNext.PersistenceVerified -and -not $cpNext.ContainsKey('Key') -and -not $cpNext.ContainsKey('CheckpointKey')) 'checkpoint advances one transition without exposing keys'
    $nextJ=$fixture.Clone();$nextJ.Payload=$cpNext.JournalPayload;$nextJ.Mac=$cpNext.JournalMac;$nextJ.ExpectedHead=$cpNext.JournalHead
    $nextC=@{Journal=$nextJ;CheckpointKey=$cpKey;CheckpointPayload=$cpNext.CheckpointPayload;CheckpointMac=$cpNext.CheckpointMac;ExpectedCheckpointHead=$cpNext.CheckpointHead}
    Assert-Case ((Read-B06Checkpoint @nextC).Generation -eq 5) 'checkpoint next record roundtrip'
    $replayed=$cp.Clone();$replayed.ExpectedCheckpointHead=$cpNext.CheckpointHead
    Assert-CheckpointRefused $replayed 'older valid checkpoint rejected by external head'
    $pair=Test-B06CheckpointPair -InputCheckpoint $cp -Transition $cpNext
    Assert-Case ($pair.Next -ceq $cpNext.CheckpointHead -and $pair.ExternalAdvanceRequired -and -not $pair.ExecutionAuthorized) 'validated pair requires independent advance'
    $anchored=Get-B06AnchoredRecoveryPlan -InputCheckpoint $cp -Observed $reviewArgs.Observed -CurrentBaseline $baseline -CurrentEpoch $epoch -NowTick 1005
    Assert-Case (($anchored.Candidates -join ',') -ceq 'wsl,docker' -and $anchored.CheckpointHead -ceq $cp.ExpectedCheckpointHead -and -not $anchored.ExecutionAuthorized) 'recovery bound to authenticated checkpoint'
    foreach($change in @(@{PreviousCheckpoint=('0'*64)},@{Generation=6},@{JournalMac=('0'*64)},@{CheckpointMac=('0'*64)})) {
        $bad=$cpNext.Clone();foreach($k in $change.Keys){$bad[$k]=$change[$k]}
        $refused=$false;try{Test-B06CheckpointPair -InputCheckpoint $cp -Transition $bad|Out-Null}catch{$refused=$true}
        Assert-Case $refused "checkpoint pair refuses $($change.Keys -join ',')"
    }
    # Even correctly MACed records cannot silently rewrite earlier events or clock binding.
    foreach($change in @('history','clock')) {
        $doc=ConvertFrom-Json ([Text.Encoding]::UTF8.GetString($nextJ.Payload))
        if($change -eq 'history'){$doc.events[0].tick=1000}else{$doc.frequency=2000}
        $raw=$doc|ConvertTo-Json -Depth 8 -Compress
        $altered=$nextJ.Clone();$altered.Payload=[Text.Encoding]::UTF8.GetBytes($raw);$altered.Mac=Get-B06JournalMac -Key $key -Payload $altered.Payload;$altered.ExpectedHead=Get-B06Fingerprint $raw
        $alteredCp=Make-CheckpointFixture $altered 5 $cp.ExpectedCheckpointHead
        $bad=$cpNext.Clone();$bad.JournalPayload=$altered.Payload;$bad.JournalMac=$altered.Mac;$bad.JournalHead=$altered.ExpectedHead;$bad.CheckpointPayload=$alteredCp.CheckpointPayload;$bad.CheckpointMac=$alteredCp.CheckpointMac;$bad.CheckpointHead=$alteredCp.ExpectedCheckpointHead
        $refused=$false;try{Test-B06CheckpointPair -InputCheckpoint $cp -Transition $bad|Out-Null}catch{$refused=$true}
        Assert-Case $refused "authenticated rewrite refused $change"
    }
    $watchStatus=& $watchdog -StatusOnly | ConvertFrom-Json
    Assert-Case (-not $watchStatus.LiveExecutionAuthorized -and -not $watchStatus.Armed -and -not $watchStatus.ProtectedJournalIntegrated -and $watchStatus.DeadlineSeconds -eq 600) 'watchdog status locked'
    $refused=$false;try { & $watchdog | Out-Null } catch { $refused=$_.Exception.Message -match 'execution is disabled' }
    Assert-Case $refused 'watchdog default refuses before operations'
} finally {Remove-Module B06WindowsFirewallAdapter -ErrorAction SilentlyContinue}
Write-Output "STATIC_FICTIONAL_PASS=$count"
