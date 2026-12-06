param([Parameter(Mandatory=$true)][string]$VmId)
$ErrorActionPreference='Stop'
$vm=[guid]::ParseExact($VmId,'D').ToString('D')
$collector=Join-Path $PSScriptRoot 'observe_b06_hcs_events.ps1'
$sequence=0
while($sequence -lt 600){
    $line=[Console]::ReadLine()
    if($null -eq $line){break}
    if($line.Length -gt 64 -or $line -cnotmatch '^([1-9][0-9]{0,2}):([1-9][0-9]{0,18})$'){throw 'invalid worker request'}
    $number=[int]$Matches[1]
    $cursor=[long]$Matches[2]
    if($number -ne ($sequence+1)){throw 'worker sequence mismatch'}
    $raw=& $collector -Cursor $cursor -VmId $vm
    $response=[ordered]@{sequence=$number;cursor=$cursor;window=($raw|ConvertFrom-Json)}|ConvertTo-Json -Depth 9 -Compress
    if([Text.Encoding]::UTF8.GetByteCount($response) -gt 1048575){throw 'worker response bound'}
    [Console]::WriteLine($response)
    [Console]::Out.Flush()
    $sequence=$number
}
