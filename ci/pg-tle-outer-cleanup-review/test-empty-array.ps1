# Pure synthetic array/cardinality test for the inert #543 cleanup proposal.
# No I/O, PostgreSQL, firewall or scheduled-task command; not a dispatch target.
Set-StrictMode -Version 3
$ErrorActionPreference='Stop'
function Fake-Pidfiles([int]$Count) {
 for($i=0;$i -lt $Count;$i++){[pscustomobject]@{SyntheticOrdinal=$i}}
}
$cases=@(
 @{Name='ABSENT_WORK';Exists=$false;N=0;Live=$false;Owned=$true},
 @{Name='EMPTY_WORK';Exists=$true;N=0;Live=$false;Owned=$true},
 @{Name='SINGLE_MARKER';Exists=$true;N=1;Live=$false;Owned=$true},
 @{Name='MULTIPLE_MARKERS';Exists=$true;N=3;Live=$false;Owned=$true},
 @{Name='LIVE_OWNED';Exists=$true;N=0;Live=$true;Owned=$true},
 @{Name='NONOWNED';Exists=$true;N=0;Live=$false;Owned=$false}
)
$passed=0
foreach($case in $cases){
 $oldCount=$null;$oldErrorType=$null
 try{
  $old=if($case.Exists){@(Fake-Pidfiles $case.N)}else{@()}
  $oldCount=$old.Count
 }catch{$oldErrorType=$_.Exception.GetType().FullName}
 $pidfiles=@()
 if($case.Exists){$pidfiles=@(Fake-Pidfiles $case.N)}
 if($pidfiles -isnot [array] -or $pidfiles.Count -ne $case.N){throw 'candidate cardinality failed'}
 $pidfile=$pidfiles.Count -gt 0
 # Purely test the pre-existing decision predicate; never act on the result.
 $candidateDecision=!$case.Live -and $case.Owned -and !$pidfile
 $expectedDecision=!$case.Live -and $case.Owned -and ($case.N -eq 0)
 if($candidateDecision -ne $expectedDecision){throw 'candidate predicate differs from expected'}
 [pscustomobject]@{case=$case.Name;oldCount=$oldCount;oldErrorType=$oldErrorType;candidateCount=$pidfiles.Count;predicateMatches=$true}|ConvertTo-Json -Compress
 $passed++
}
if($passed -ne 6){throw 'incomplete synthetic test'}
Write-Output 'PASS_SYNTHETIC_CARDINALITY_AND_PREDICATE_6_OF_6'
