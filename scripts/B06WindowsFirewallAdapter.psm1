# Preparation source only. No exported live mutation entrypoint.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Assert-B06LiveDisabled {
    throw 'B-06 live firewall execution is disabled in this candidate'
}

function Get-B06RuleSpecification {
    param([Parameter(Mandatory)][string]$Session, [Parameter(Mandatory)][ValidateSet('docker','wsl')][string]$Kind)
    if ($Session -cnotmatch '\A[0-9a-f]{32}\z') { throw 'Invalid exact session' }
    $name = "MirrorMind-B06-$Session-$Kind"
    $common = @{Name=$name; DisplayName=$name; Direction='Outbound'; Action='Block'; Enabled='True'; Protocol='Any'; PolicyStore='PersistentStore'; ErrorAction='Stop'}
    if ($Kind -eq 'docker') {
        $common.Program = 'C:\Program Files\Docker\Docker\resources\com.docker.backend.exe'
        $common.Profile = 'Any'; $common.LocalAddress = 'Any'; $common.RemoteAddress = 'Any'
        return @{Kind='docker'; Name=$name; Parameters=$common}
    }
    $common.VMCreatorId = '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}'
    $common.Profiles = 'Any'; $common.LocalAddresses = 'Any'; $common.RemoteAddresses = 'Any'
    return @{Kind='wsl'; Name=$name; Parameters=$common}
}

function Get-B06Fingerprint {
    param([Parameter(Mandatory)][string]$CanonicalObservation)
    if ($CanonicalObservation.Length -gt 131072 -or $CanonicalObservation.Length -eq 0) { throw 'Invalid observation size' }
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($CanonicalObservation)))).Replace('-','').ToLowerInvariant() }
    finally { $sha.Dispose() }
}

function Test-B06ConfirmedOwnership {
    param([Parameter(Mandatory)][string]$Session,[Parameter(Mandatory)][ValidateSet('docker','wsl')][string]$Kind,
          [Parameter(Mandatory)][hashtable]$Confirmed,[Parameter(Mandatory)][hashtable]$Observed)
    $spec = Get-B06RuleSpecification -Session $Session -Kind $Kind
    foreach ($record in @($Confirmed,$Observed)) {
        if ($record.Count -ne 5 -or @('Name','Store','InstanceId','Fingerprint','Phase' | Where-Object { -not $record.ContainsKey($_) }).Count -ne 0) { return $false }
        if ($record.Name -cne $spec.Name -or $record.Store -cne 'PersistentStore' -or $record.Phase -cnotin @('confirmed','observed')) { return $false }
        if ($record.InstanceId -isnot [string] -or [string]::IsNullOrWhiteSpace($record.InstanceId) -or $record.InstanceId.Length -gt 512) { return $false }
        if ($record.Fingerprint -isnot [string] -or $record.Fingerprint -cnotmatch '\A[0-9a-f]{64}\z') { return $false }
    }
    return ($Confirmed.Phase -ceq 'confirmed' -and $Observed.Phase -ceq 'observed' -and $Confirmed.InstanceId -ceq $Observed.InstanceId -and $Confirmed.Fingerprint -ceq $Observed.Fingerprint)
}

function Get-B06LocalRuleObservation {
    param([string]$Session,[ValidateSet('docker','wsl')][string]$Kind)
    Assert-B06LiveDisabled
    $spec = Get-B06RuleSpecification -Session $Session -Kind $Kind
    if ($Kind -eq 'docker') {
        $items = @(NetSecurity\Get-NetFirewallRule -Name $spec.Name -PolicyStore PersistentStore -ErrorAction Stop)
    } else {
        $items = @(NetSecurity\Get-NetFirewallHyperVRule -Name $spec.Name -PolicyStore PersistentStore -ErrorAction Stop)
    }
    if ($items.Count -ne 1 -or $items[0].Name -cne $spec.Name) { throw 'Ambiguous local rule' }
    $rule = $items[0]
    if ($null -eq $rule.CimInstanceProperties['InstanceID'] -or [string]::IsNullOrWhiteSpace([string]$rule.InstanceID)) { throw 'Missing local instance identity' }
    $parts = [ordered]@{}
    foreach ($prop in @($rule.CimInstanceProperties | Sort-Object Name)) {
        $parts[$prop.Name] = $prop.Value
    }
    $filters = [ordered]@{}
    if ($Kind -eq 'docker') {
        # Full CIM properties of associated rule filters, not merely the display name.
        $associated = [ordered]@{
            Address=@($rule | NetSecurity\Get-NetFirewallAddressFilter -ErrorAction Stop)
            Application=@($rule | NetSecurity\Get-NetFirewallApplicationFilter -ErrorAction Stop)
            Port=@($rule | NetSecurity\Get-NetFirewallPortFilter -ErrorAction Stop)
            Interface=@($rule | NetSecurity\Get-NetFirewallInterfaceFilter -ErrorAction Stop)
            InterfaceType=@($rule | NetSecurity\Get-NetFirewallInterfaceTypeFilter -ErrorAction Stop)
            Security=@($rule | NetSecurity\Get-NetFirewallSecurityFilter -ErrorAction Stop)
            Service=@($rule | NetSecurity\Get-NetFirewallServiceFilter -ErrorAction Stop)
        }
        foreach ($key in $associated.Keys) {
            if ($associated[$key].Count -ne 1) { throw 'Ambiguous associated filter' }
            $values = [ordered]@{}
            foreach ($prop in @($associated[$key][0].CimInstanceProperties | Sort-Object Name)) { $values[$prop.Name] = $prop.Value }
            $filters[$key] = $values
        }
    }
    $canonical = ([ordered]@{Rule=$parts; Filters=$filters} | ConvertTo-Json -Depth 12 -Compress)
    return @{Object=$rule; Identity=@{Name=$spec.Name; Store='PersistentStore'; InstanceId=[string]$rule.InstanceID; Fingerprint=(Get-B06Fingerprint $canonical); Phase='observed'}}
}

function New-B06LocalRule {
    param([string]$Session,[ValidateSet('docker','wsl')][string]$Kind)
    Assert-B06LiveDisabled
    # Future integration requires authenticated local authority, exclusive fencing,
    # durable write-ahead intent, complete baseline and independently armed recovery.
    $spec = Get-B06RuleSpecification -Session $Session -Kind $Kind
    $parameters = $spec.Parameters
    if ($Kind -eq 'docker') { NetSecurity\New-NetFirewallRule @parameters | Out-Null }
    else { NetSecurity\New-NetFirewallHyperVRule @parameters | Out-Null }
    return Get-B06LocalRuleObservation -Session $Session -Kind $Kind
}

function Remove-B06ConfirmedLocalRule {
    param([string]$Session,[ValidateSet('docker','wsl')][string]$Kind,[hashtable]$Confirmed)
    Assert-B06LiveDisabled
    $actual = Get-B06LocalRuleObservation -Session $Session -Kind $Kind
    if (-not (Test-B06ConfirmedOwnership -Session $Session -Kind $Kind -Confirmed $Confirmed -Observed $actual.Identity)) { throw 'Exact confirmed ownership mismatch' }
    # InputObject is narrower than name deletion, but Windows exposes no proven
    # atomic compare-and-delete; external administrator drift remains an activation blocker.
    if ($Kind -eq 'docker') { NetSecurity\Remove-NetFirewallRule -InputObject $actual.Object -Confirm:$false -ErrorAction Stop }
    else { NetSecurity\Remove-NetFirewallHyperVRule -InputObject $actual.Object -Confirm:$false -ErrorAction Stop }
}

function Get-B06WatchdogDecision {
    param([Parameter(Mandatory)][long]$StartedTick,[Parameter(Mandatory)][long]$NowTick,
          [Parameter(Mandatory)][long]$Frequency,[Parameter(Mandatory)][bool]$EpochMatches,
          [Parameter(Mandatory)][ValidateSet('alive','lost','unknown')][string]$Controller,
          [Parameter(Mandatory)][bool]$BaselineMatches,[Parameter(Mandatory)][bool]$AmbiguousOperation,
          [Parameter(Mandatory)][bool]$ExclusiveOwner)
    if ($Frequency -le 0 -or $Frequency -gt 10000000000L -or $StartedTick -lt 0 -or $NowTick -lt 0) { throw 'Invalid monotonic observation' }
    $uncertain = (-not $EpochMatches -or $NowTick -lt $StartedTick)
    # Compare elapsed ticks; avoid adding a deadline to a potentially large tick.
    $expired = (-not $uncertain -and ($NowTick - $StartedTick) -ge (600L * $Frequency))
    $manual = ($uncertain -or -not $BaselineMatches -or $AmbiguousOperation -or -not $ExclusiveOwner -or $Controller -eq 'unknown')
    $reason = if ($manual) { 'local_operator' } elseif ($expired -or $Controller -eq 'lost') { 'recover_confirmed' } else { 'observe' }
    return @{Decision=$reason; DeadlineExpired=$expired; ClockUncertain=$uncertain; ExecutionAuthorized=$false; RestorationVerified=$false}
}

function Get-B06JournalMac {
    param([Parameter(Mandatory)][byte[]]$Key,[Parameter(Mandatory)][byte[]]$Payload)
    if ($Key.Length -ne 32 -or $Payload.Length -lt 1 -or $Payload.Length -gt 65536) { throw 'Invalid journal bounds' }
    $hmac = [Security.Cryptography.HMACSHA256]::new($Key)
    try { return ([BitConverter]::ToString($hmac.ComputeHash($Payload))).Replace('-','').ToLowerInvariant() }
    finally { $hmac.Dispose() }
}

function Test-B06ExactFields {
    param($Record,[string[]]$Fields)
    if ($null -eq $Record -or $Record -isnot [pscustomobject]) { return $false }
    $names = @($Record.PSObject.Properties.Name)
    return ($names.Count -eq $Fields.Count -and @($Fields | Where-Object { $_ -cnotin $names }).Count -eq 0)
}

function Read-B06JournalSnapshot {
    param([Parameter(Mandatory)][byte[]]$Payload,[Parameter(Mandatory)][byte[]]$Key,
          [Parameter(Mandatory)][string]$Mac,[Parameter(Mandatory)][string]$ExpectedHead,
          [Parameter(Mandatory)][string]$ExpectedSession,[Parameter(Mandatory)][string]$ExpectedPlan,
          [Parameter(Mandatory)][string]$ExpectedBaseline)
    if ($ExpectedSession -cnotmatch '\A[0-9a-f]{32}\z') { throw 'Invalid journal session' }
    foreach ($value in @($Mac,$ExpectedHead,$ExpectedPlan,$ExpectedBaseline)) {
        if ($value -cnotmatch '\A[0-9a-f]{64}\z') { throw 'Invalid journal digest' }
    }
    $actual = Get-B06JournalMac -Key $Key -Payload $Payload
    $difference = 0
    for ($i=0;$i -lt 64;$i++) { $difference = $difference -bor ([int][char]$actual[$i] -bxor [int][char]$Mac[$i]) }
    if ($difference -ne 0) { throw 'Journal authentication failed' }
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $raw = $utf8.GetString($Payload)
    if ((Get-B06Fingerprint $raw) -cne $ExpectedHead) { throw 'Journal head/checkpoint mismatch' }
    $doc = ConvertFrom-Json -InputObject $raw -ErrorAction Stop
    if (-not (Test-B06ExactFields $doc @('schema','session','plan','baseline','epoch','started','frequency','events'))) { throw 'Invalid journal schema' }
    if ($doc.schema -isnot [int] -or $doc.schema -ne 1 -or $doc.session -isnot [string] -or $doc.plan -isnot [string] -or $doc.baseline -isnot [string] -or $doc.session -cne $ExpectedSession -or $doc.plan -cne $ExpectedPlan -or $doc.baseline -cne $ExpectedBaseline -or $doc.epoch -isnot [string] -or $doc.epoch -cnotmatch '\A[0-9a-f]{64}\z') { throw 'Journal binding mismatch' }
    if (($doc.started -isnot [int] -and $doc.started -isnot [long]) -or $doc.started -lt 0 -or ($doc.frequency -isnot [int] -and $doc.frequency -isnot [long]) -or $doc.frequency -le 0 -or $doc.frequency -gt 10000000000L -or $doc.events -isnot [array] -or $doc.events.Count -gt 8) { throw 'Invalid journal bounds' }
    $state = @{docker=@{Phase='new';Identity=$null};wsl=@{Phase='new';Identity=$null}}
    $last = [long]$doc.started; $seq = 0
    foreach ($event in $doc.events) {
        $seq++
        if (-not (Test-B06ExactFields $event @('seq','kind','phase','tick','identity'))) { throw 'Invalid journal event' }
        if ($event.seq -isnot [int] -or $event.seq -ne $seq -or $event.kind -isnot [string] -or $event.kind -cnotin @('docker','wsl') -or $event.phase -isnot [string] -or ($event.tick -isnot [int] -and $event.tick -isnot [long]) -or $event.tick -lt $last) { throw 'Invalid journal sequence' }
        $old = $state[$event.kind]
        $required = switch -CaseSensitive ($event.phase) { 'intent' {'new'} 'confirmed' {'intent'} 'remove_intent' {'confirmed'} 'removed' {'remove_intent'} default {throw 'Unknown phase'} }
        if ($old.Phase -cne $required) { throw 'Invalid journal transition' }
        if ($event.phase -cin @('intent','confirmed') -and ([long]$event.tick - [long]$doc.started) -ge (600L * [long]$doc.frequency)) { throw 'Journal creation deadline expired' }
        if ($event.phase -ceq 'intent') {
            if ($null -ne $event.identity) { throw 'Intent cannot establish ownership' }
            $identity = $null
        } else {
            if (-not (Test-B06ExactFields $event.identity @('Name','Store','InstanceId','Fingerprint','Phase'))) { throw 'Invalid identity fields' }
            $identity = @{}; foreach ($prop in $event.identity.PSObject.Properties) { $identity[$prop.Name] = $prop.Value }
            $observed = $identity.Clone(); $observed.Phase = 'observed'
            if (-not (Test-B06ConfirmedOwnership -Session $ExpectedSession -Kind $event.kind -Confirmed $identity -Observed $observed)) { throw 'Invalid confirmed identity' }
            if ($event.phase -cne 'confirmed' -and -not (Test-B06ConfirmedOwnership -Session $ExpectedSession -Kind $event.kind -Confirmed $old.Identity -Observed $observed)) { throw 'Journal identity changed' }
        }
        $state[$event.kind] = @{Phase=$event.phase;Identity=$identity}
        $last = [long]$event.tick
    }
    return @{Session=$ExpectedSession;Plan=$ExpectedPlan;Baseline=$ExpectedBaseline;Epoch=$doc.epoch;Started=[long]$doc.started;Frequency=[long]$doc.frequency;Last=$last;Head=$ExpectedHead;State=$state;Count=$seq;CustodyVerified=$false;ExecutionAuthorized=$false}
}

function Get-B06JournalRecoveryPlan {
    param([Parameter(Mandatory)][hashtable]$Snapshot,[Parameter(Mandatory)][hashtable]$Observed,
          [Parameter(Mandatory)][string]$CurrentBaseline,[Parameter(Mandatory)][string]$CurrentEpoch,
          [Parameter(Mandatory)][long]$NowTick)
    $conflicts = @(); $candidates = @()
    if ($CurrentBaseline -cne $Snapshot.Baseline -or $CurrentEpoch -cne $Snapshot.Epoch -or $NowTick -lt $Snapshot.Last) { $conflicts += 'baseline_or_clock' }
    if (@($Observed.Keys | Where-Object { $_ -cnotin @('docker','wsl') }).Count -gt 0) { $conflicts += 'foreign_observation' }
    foreach ($kind in @('wsl','docker')) {
        $row = $Snapshot.State[$kind]; $present = $Observed.ContainsKey($kind)
        if ($row.Phase -ceq 'confirmed') {
            if ($present -and (Test-B06ConfirmedOwnership -Session $Snapshot.Session -Kind $kind -Confirmed $row.Identity -Observed $Observed[$kind])) { $candidates += $kind }
            else { $conflicts += $kind }
        } elseif ($row.Phase -cin @('intent','remove_intent') -or $present -or $row.Phase -cnotin @('new','removed')) { $conflicts += $kind }
    }
    if ($conflicts.Count -gt 0) { $candidates = @() }
    return @{Candidates=@($candidates);Conflicts=@($conflicts);LocalOperatorRequired=($conflicts.Count -gt 0);ExecutionAuthorized=$false;RestorationVerified=$false}
}

function New-B06JournalTransition {
    param([Parameter(Mandatory)][hashtable]$InputSnapshot,[Parameter(Mandatory)][string]$CurrentEpoch,
          [Parameter(Mandatory)][ValidateSet('docker','wsl')][string]$Kind,
          [Parameter(Mandatory)][ValidateSet('intent','confirmed','remove_intent','removed')][string]$Phase,
          [Parameter(Mandatory)][long]$Tick,[hashtable]$Identity)
    $old = Read-B06JournalSnapshot @InputSnapshot
    if ($CurrentEpoch -cne $old.Epoch) { throw 'Journal epoch changed' }
    $doc = ConvertFrom-Json ([Text.UTF8Encoding]::new($false,$true).GetString($InputSnapshot.Payload))
    $doc.events = @($doc.events) + @([ordered]@{seq=($old.Count+1);kind=$Kind;phase=$Phase;tick=$Tick;identity=$Identity})
    $raw = $doc | ConvertTo-Json -Depth 8 -Compress
    $bytes = [Text.Encoding]::UTF8.GetBytes($raw)
    $next = $InputSnapshot.Clone(); $next.Payload=$bytes; $next.Mac=Get-B06JournalMac -Key $next.Key -Payload $bytes; $next.ExpectedHead=Get-B06Fingerprint $raw
    $verified = Read-B06JournalSnapshot @next
    return @{Payload=$bytes;Mac=$next.Mac;Head=$next.ExpectedHead;PreviousHead=$old.Head;Count=$verified.Count;PersistenceVerified=$false;ExecutionAuthorized=$false}
}

function Assert-B06ProtectedJournalItem {
    param([string]$LiteralPath,[bool]$Directory)
    Assert-B06LiveDisabled
    $item = Get-Item -LiteralPath $LiteralPath -Force -ErrorAction Stop
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0 -or $item.PSIsContainer -ne $Directory) { throw 'Unexpected journal path type' }
    $acl = Get-Acl -LiteralPath $LiteralPath -ErrorAction Stop
    $trusted = @('S-1-5-18','S-1-5-32-544')
    $owner = $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value
    if ($owner -notin $trusted -or -not $acl.AreAccessRulesProtected -or -not $acl.AreAccessRulesCanonical) { throw 'Journal ACL not protected' }
    $rules = @($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
    if ($rules.Count -ne 2) { throw 'Unexpected journal ACL cardinality' }
    foreach ($sid in $trusted) {
        $matches = @($rules | Where-Object { $_.IdentityReference.Value -eq $sid -and $_.AccessControlType -eq 'Allow' -and -not $_.IsInherited -and $_.FileSystemRights -eq [Security.AccessControl.FileSystemRights]::FullControl })
        if ($matches.Count -ne 1) { throw 'Unexpected journal ACL' }
    }
}

function Get-B06ProtectedJournalDirectory {
    param([string]$Session)
    Assert-B06LiveDisabled
    if ($Session -cnotmatch '\A[0-9a-f]{32}\z') { throw 'Invalid journal session' }
    $root = Join-Path ([Environment]::GetFolderPath('CommonApplicationData')) 'MirrorMind\B06Recovery'
    $folder = Join-Path $root $Session
    # This checks the protected root and session directory, not the complete
    # ancestor chain or race-free handle custody. Those remain activation gates.
    Assert-B06ProtectedJournalItem -LiteralPath $root -Directory $true
    Assert-B06ProtectedJournalItem -LiteralPath $folder -Directory $true
    return $folder
}

function Read-B06ProtectedJournalFile {
    param([string]$Session,[string]$ExpectedHead)
    Assert-B06LiveDisabled
    if ($ExpectedHead -cnotmatch '\A[0-9a-f]{64}\z') { throw 'Invalid journal head' }
    $folder = Get-B06ProtectedJournalDirectory -Session $Session
    $path = Join-Path $folder ($ExpectedHead + '.journal')
    Assert-B06ProtectedJournalItem -LiteralPath $path -Directory $false
    $stream = [IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    try {
        if ($stream.Length -lt 1 -or $stream.Length -gt 65536) { throw 'Invalid journal file length' }
        $data = New-Object byte[] ([int]$stream.Length)
        $offset = 0
        while ($offset -lt $data.Length) {
            $read = $stream.Read($data,$offset,$data.Length-$offset)
            if ($read -le 0) { throw 'Truncated journal file' }; $offset += $read
        }
        if ($stream.ReadByte() -ne -1) { throw 'Journal file grew' }
        $raw = [Text.UTF8Encoding]::new($false,$true).GetString($data)
        if ((Get-B06Fingerprint $raw) -cne $ExpectedHead) { throw 'Journal file head mismatch' }
        return ,$data
    } finally { $stream.Dispose() }
}

function Write-B06ImmutableJournalFile {
    param([string]$Session,[string]$Head,[byte[]]$Payload)
    Assert-B06LiveDisabled
    if ($Head -cnotmatch '\A[0-9a-f]{64}\z' -or $Payload.Length -lt 1 -or $Payload.Length -gt 65536) { throw 'Invalid journal record' }
    if ((Get-B06Fingerprint ([Text.UTF8Encoding]::new($false,$true).GetString($Payload))) -cne $Head) { throw 'Journal write head mismatch' }
    $folder = Get-B06ProtectedJournalDirectory -Session $Session
    $path = Join-Path $folder ($Head + '.journal')
    # CreateNew prevents overwrite. Explicit protected ACL at file creation is
    # required; never create an inheritable file and repair its ACL afterward.
    $security = [Security.AccessControl.FileSecurity]::new()
    $security.SetAccessRuleProtection($true,$false)
    $security.SetOwner([Security.Principal.SecurityIdentifier]::new('S-1-5-32-544'))
    foreach ($sid in @('S-1-5-18','S-1-5-32-544')) {
        $rule = [Security.AccessControl.FileSystemAccessRule]::new([Security.Principal.SecurityIdentifier]::new($sid),[Security.AccessControl.FileSystemRights]::FullControl,[Security.AccessControl.AccessControlType]::Allow)
        $security.AddAccessRule($rule)
    }
    $stream = [IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[Security.AccessControl.FileSystemRights]::Write,[IO.FileShare]::None,4096,[IO.FileOptions]::WriteThrough,$security)
    try { $stream.Write($Payload,0,$Payload.Length); $stream.Flush($true) }
    finally { $stream.Dispose() }
    Assert-B06ProtectedJournalItem -LiteralPath $path -Directory $false
    # A separate authenticated checkpoint must advance only after durable readback.
    # This helper intentionally does not advance any checkpoint or grant authority.
}

function Enter-B06SharedRecoveryMutex {
    Assert-B06LiveDisabled
    # Both future controller and recovery owner must use this exact lock. Its DACL
    # and existing-object ownership must be independently validated before activation.
    $mutex = [Threading.Mutex]::new($false,'Global\MirrorMind-B06-IsolationRecovery')
    $held = $false
    try {
        try { $held = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $held=$true; throw 'Abandoned lock; local operator required' }
        if (-not $held) { throw 'Concurrent operation owner' }
        return $mutex
    } catch { if ($held) { $mutex.ReleaseMutex() }; $mutex.Dispose(); throw }
}

function Invoke-B06JournaledRecovery {
    param([hashtable]$Snapshot,[hashtable]$Observed,[string]$CurrentBaseline,[string]$CurrentEpoch,[long]$NowTick)
    Assert-B06LiveDisabled
    $mutex = Enter-B06SharedRecoveryMutex
    try {
        $review = Get-B06JournalRecoveryPlan -Snapshot $Snapshot -Observed $Observed -CurrentBaseline $CurrentBaseline -CurrentEpoch $CurrentEpoch -NowTick $NowTick
        if ($review.LocalOperatorRequired) { throw 'Ambiguous recovery; local operator required' }
        # Do not dispatch until protected journal writer, fresh full policy readback,
        # independently anchored checkpoint and ownership of the shared lock are integrated.
        throw 'Live journal persistence and ownership reconciliation are not armed'
    } finally { $mutex.ReleaseMutex(); $mutex.Dispose() }
}

function Get-B06AdapterStatus {
    return @{LiveExecutionAuthorized=$false; LiveEntryPointsExported=$false; FullBaselineVerified=$false; AtomicOwnershipVerified=$false; IndependentRecoveryArmed=$false;ProtectedJournalCustodyVerified=$false;ExternalCheckpointIntegrated=$false;RecoveryDispatchIntegrated=$false}
}

Export-ModuleMember -Function Get-B06RuleSpecification,Get-B06Fingerprint,Test-B06ConfirmedOwnership,Get-B06WatchdogDecision,Get-B06AdapterStatus,Get-B06JournalMac,Read-B06JournalSnapshot,Get-B06JournalRecoveryPlan,New-B06JournalTransition
