# Read-only optional shell diagnosis; not a PostgreSQL/backend diagnosis.
$ErrorActionPreference = 'Stop'
if (-not [OperatingSystem]::IsWindows()) { throw 'Windows only' }
Add-Type -TypeDefinition @'
using System;
using Microsoft.Win32.SafeHandles;
using System.Runtime.InteropServices;
public static class PgExtWinHostedReadOnlyToken {
  [DllImport("advapi32.dll",SetLastError=true)]
  private static extern bool GetTokenInformation(SafeAccessTokenHandle token,int type,out int value,int length,out int returned);
  public static int GetInt(SafeAccessTokenHandle token,int type) {
    int n,v;
    return GetTokenInformation(token,type,out v,sizeof(int),out n) && n==sizeof(int) ? v : -1;
  }
}
'@
$who=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
  $e=[PgExtWinHostedReadOnlyToken]::GetInt($who.AccessToken,20)
  $t=[PgExtWinHostedReadOnlyToken]::GetInt($who.AccessToken,18)
  $adm=[Security.Principal.WindowsPrincipal]::new($who).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  $withGroup=@($who.Groups | Where-Object { $_.Value -ceq 'S-1-5-32-544' }).Count -gt 0
  $known=($e -in @(0,1)) -and ($t -in @(1,2,3))
  $result=[ordered]@{schema='pgextwin.hosted-shell-token-diagnostic/v1'; queryComplete=$known; elevation=$e; elevationType=$t; administrator=$adm; adminGroupPresent=$withGroup; system=$who.IsSystem; postgresStarted=$false; backendTokenVerified=$false; kcacheFunctionalPass=$false}
  Write-Output ('PGEXTWIN_HOSTED_TOKEN_DIAGNOSTIC ' + ($result | ConvertTo-Json -Compress))
} finally { $who.Dispose() }
