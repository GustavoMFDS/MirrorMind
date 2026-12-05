# Source preparation only: no task/service registration or launch.
[CmdletBinding()]
param([switch]$StatusOnly)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Invoke-B06WatchdogLoop {
    param([Parameter(Mandatory)][string]$Session,[Parameter(Mandatory)][long]$StartedTick,
          [Parameter(Mandatory)][int]$ControllerPid,[Parameter(Mandatory)][long]$ControllerCreationUtcTicks,
          [Parameter(Mandatory)][string]$ProtectedJournalPath)
    throw 'B-06 live watchdog loop is disabled in this candidate'
    if ($Session -cnotmatch '\A[0-9a-f]{32}\z' -or $ControllerPid -le 0 -or $ControllerCreationUtcTicks -le 0) { throw 'Invalid exact session/controller' }
    $frequency = [Diagnostics.Stopwatch]::Frequency
    $now = [Diagnostics.Stopwatch]::GetTimestamp()
    if ($StartedTick -lt 0 -or $StartedTick -gt $now) { throw 'Uncertain monotonic epoch' }
    # A trusted protected session descriptor must bind PID and creation time;
    # a PID alone is not sufficient authority or protection from PID reuse.
    $controller = [Diagnostics.Process]::GetProcessById($ControllerPid)
    try {
        if ($controller.StartTime.ToUniversalTime().Ticks -ne $ControllerCreationUtcTicks) { throw 'Controller identity changed' }
        # Keep the process handle and wait locally, independent of remote traffic.
        # No process termination: a still-active controller at expiry needs local recovery.
        $lost = $false
        while (([Diagnostics.Stopwatch]::GetTimestamp() - $StartedTick) -lt (600L * $frequency)) {
            if ($controller.WaitForExit(100)) { $lost=$true; break }
        }
        if (-not $lost -and -not $controller.HasExited) { throw 'Deadline reached with controller active; local operator required' }
    } finally { $controller.Dispose() }

    # Only acquire recovery ownership after the controller has exited. This is
    # not proof of fencing until the actual controller uses the same protected lock.
    $mutex = [Threading.Mutex]::new($false,'Global\MirrorMind-B06-IsolationRecovery')
    $held = $false
    try {
        try { $held = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $held=$true; throw 'Abandoned recovery lock; local operator required' }
        if (-not $held) { throw 'Concurrent recovery owner' }
        # Intentional second refusal. The protected journal's authenticated reader,
        # complete baseline comparison, and exact recovery dispatch are not wired.
        # A path, PID and mutex alone must never authorize deleting firewall rules.
        throw 'Protected journal/recovery integration unavailable; local operator required'
    } finally {
        if ($held) { $mutex.ReleaseMutex() }
        $mutex.Dispose()
    }
}

if ($StatusOnly) {
    [ordered]@{LiveExecutionAuthorized=$false; Installed=$false; Armed=$false; DeadlineSeconds=600; IndependentRecoveryVerified=$false; RestorationVerified=$false; ProtectedJournalIntegrated=$false} | ConvertTo-Json -Compress
    return
}
throw 'B-06 operational watchdog execution is disabled in this candidate'
