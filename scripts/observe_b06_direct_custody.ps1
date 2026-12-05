# Read-only descriptor acquisition for the exact B-06 profile and client paths.
param(
    [Parameter(Mandatory=$true)][string]$Profile,
    [Parameter(Mandatory=$true)][string]$Executable,
    [Parameter(Mandatory=$true)][string]$ProfileDigest
)
$ErrorActionPreference = 'Stop'
if($ProfileDigest -cnotmatch '^[0-9a-f]{64}$'){throw 'invalid profile digest'}
if(-not [IO.Path]::IsPathRooted($Profile) -or -not [IO.Path]::IsPathRooted($Executable)){throw 'absolute paths required'}
$Profile = [IO.Path]::GetFullPath($Profile)
$Executable = [IO.Path]::GetFullPath($Executable)
if((Split-Path $Profile -Leaf) -cnotmatch '^b06-client-[0-9a-f]{32}$' -or (Split-Path $Executable -Leaf) -ine 'docker.exe'){throw 'unexpected object name'}
$meta = 'config\contexts\meta\fe9c6bd7a66301f49ca9b6a70b217107cd1284598bfc254700c989b916da791e'
$expected = [ordered]@{}
function Add-Path([string]$Path,[bool]$Directory) {
    if($expected.Contains($Path)){
        if($expected[$Path] -ne $Directory){throw 'path type conflict'}
    }else{$expected[$Path]=$Directory}
}
Add-Path $Profile $true
foreach($rel in @('config','config\contexts','config\contexts\meta',$meta,'home','temp','work')){
    Add-Path (Join-Path $Profile $rel) $true
}
foreach($rel in @('config\config.json',"$meta\meta.json")){Add-Path (Join-Path $Profile $rel) $false}
Add-Path $Executable $false
foreach($start in @($Profile,$Executable)){
    $p = [IO.Directory]::GetParent($start)
    while($null -ne $p){Add-Path $p.FullName $true; $p=$p.Parent}
}
if($expected.Count -gt 128){throw 'inventory bound'}
$rows=@()
foreach($p in $expected.Keys){
    $item=Get-Item -LiteralPath $p -Force
    if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.PSIsContainer -ne $expected[$p]){throw 'unexpected object type'}
    $a=Get-Acl -LiteralPath $p
    $bytes=$a.GetSecurityDescriptorBinaryForm()
    $sha=[Security.Cryptography.SHA256]::Create()
    try{$digest=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
    $raw=[Security.AccessControl.RawSecurityDescriptor]::new($bytes,0)
    $present=($null -ne $raw.DiscretionaryAcl -and [bool]($raw.ControlFlags -band [Security.AccessControl.ControlFlags]::DiscretionaryAclPresent))
    $aces=@()
    if($present){
        if($raw.DiscretionaryAcl.Count -gt 128){throw 'ACE bound'}
        foreach($ace in $raw.DiscretionaryAcl){
            $sid=$null; $mask=0
            if($ace -is [Security.AccessControl.KnownAce]){
                $sid=$ace.SecurityIdentifier.Value
                $mask=([int64]$ace.AccessMask -band 4294967295L)
            }
            $aces+=@{type=[int]$ace.AceType;sid=$sid;mask=$mask;flags=[int]$ace.AceFlags}
        }
    }
    $rows+=@{path=$p;directory=[bool]$expected[$p];owner=$raw.Owner.Value;protected=[bool]$a.AreAccessRulesProtected;
             canonical=[bool]$a.AreAccessRulesCanonical;dacl_present=[bool]$present;aces=$aces;descriptor_sha256=$digest}
}
[ordered]@{schema=1;profile_digest=$ProfileDigest;expected=$expected;rows=$rows}|ConvertTo-Json -Depth 8 -Compress
