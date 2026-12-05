param(
    [Parameter(Mandatory=$true)][long]$Cursor,
    [Parameter(Mandatory=$true)][string]$VmId
)
$ErrorActionPreference='Stop'
$channel='Microsoft-Windows-Hyper-V-Compute-Operational'
$provider='Microsoft-Windows-Hyper-V-Compute'
$vm=[guid]::ParseExact($VmId,'D').ToString('D')
if($Cursor -le 0){throw 'invalid cursor'}
function HashText([string]$text){
    $sha=[Security.Cryptography.SHA256]::Create()
    try{([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($text)))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
}
function ReadRecords([string]$xpath,[bool]$reverse,[int]$max){
    $q=[System.Diagnostics.Eventing.Reader.EventLogQuery]::new($channel,[System.Diagnostics.Eventing.Reader.PathType]::LogName,$xpath)
    $q.ReverseDirection=$reverse
    $reader=[System.Diagnostics.Eventing.Reader.EventLogReader]::new($q)
    try{
        for($i=0;$i -lt $max;$i++){
            $e=$reader.ReadEvent([TimeSpan]::FromMilliseconds(500))
            if($null -eq $e){break}
            try{
                $xml=$e.ToXml()
                if($xml.Length -gt 65536){throw 'event size bound'}
                $d=([xml]$xml).Event.UserData.VmlEventLog
                $systemId=[string]$d.SystemId
                $result=[string]$d.Result
                $request='';$resource=''
                if($e.Id -eq 2007 -and $systemId -eq $vm){
                    try{$p=([string]$d.Parameter0)|ConvertFrom-Json -ErrorAction Stop;$request=[string]$p.RequestType;$resource=[string]$p.ResourcePath}catch{}
                }
                if($resource.Length -gt 256 -or $request.Length -gt 32){throw 'event field bound'}
                [ordered]@{record=[long]$e.RecordId;id=[int]$e.Id;provider=[string]$e.ProviderName;channel=[string]$e.LogName;vm=$systemId.ToLowerInvariant();result=$result;request=$request;resource=$resource;sha256=(HashText $xml)}
            }finally{$e.Dispose()}
        }
    }finally{$reader.Dispose()}
}
$clock=[Diagnostics.Stopwatch]::StartNew()
$log=Get-WinEvent -ListLog $channel
if(-not $log.IsEnabled){throw 'channel disabled'}
$oldest=[long]$log.OldestRecordNumber
$anchor=@(ReadRecords "*[System[EventRecordID=$Cursor]]" $false 2)
$latest=@(ReadRecords '*' $true 1)
if($anchor.Count -ne 1 -or $latest.Count -ne 1 -or $oldest -gt $Cursor){throw 'anchor or boundary unavailable'}
$end=[long]$latest[0].record
if($end -lt $Cursor -or $end-$Cursor -gt 1000){throw 'window bound'}
$rows=@()
if($end -gt $Cursor){$rows=@(ReadRecords "*[System[EventRecordID > $Cursor and EventRecordID <= $end]]" $false 1001)}
if($rows.Count -ne $end-$Cursor){throw 'incomplete event window'}
$again=@(ReadRecords "*[System[EventRecordID=$Cursor]]" $false 2)
$tail=@(ReadRecords '*' $true 1)
$log2=Get-WinEvent -ListLog $channel
if($again.Count -ne 1 -or $tail.Count -ne 1 -or -not $log2.IsEnabled -or $log2.OldestRecordNumber -gt $Cursor -or $again[0].sha256 -ne $anchor[0].sha256 -or $tail[0].record -ne $end -or $tail[0].sha256 -ne $latest[0].sha256){throw 'log changed during acquisition'}
if($clock.Elapsed.TotalSeconds -gt 3){throw 'event acquisition deadline'}
[ordered]@{schema=1;channel=$channel;provider=$provider;vm=$vm;oldest_before=$oldest;oldest_after=[long]$log2.OldestRecordNumber;anchor=$anchor[0];latest=$latest[0];records=$rows;elapsed_ns=[long]($clock.ElapsedTicks*1000000000.0/[Diagnostics.Stopwatch]::Frequency);enabled=$true}|ConvertTo-Json -Depth 7 -Compress
