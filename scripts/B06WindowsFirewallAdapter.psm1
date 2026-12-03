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

function Get-B06AdapterStatus {
    return @{LiveExecutionAuthorized=$false; LiveEntryPointsExported=$false; FullBaselineVerified=$false; AtomicOwnershipVerified=$false; IndependentRecoveryArmed=$false}
}

Export-ModuleMember -Function Get-B06RuleSpecification,Get-B06Fingerprint,Test-B06ConfirmedOwnership,Get-B06WatchdogDecision,Get-B06AdapterStatus
