# Read-only examination of a disposable PostgreSQL process in the same runner.
# Never modify runner policy, switch users or acquire an elevated token.
function Assert-PgKcacheStandardToken {
    param([Parameter(Mandatory)][int]$ProcessId)
    if ($ProcessId -lt 1) { throw 'Invalid PostgreSQL PID' }
    if (-not ('PgKcacheLocalTokenAudit' -as [type])) {
        Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.Principal;

public static class PgKcacheLocalTokenAudit {
    [DllImport("kernel32.dll", SetLastError=true)]
    private static extern IntPtr OpenProcess(uint access,bool inherit,int pid);
    [DllImport("kernel32.dll", SetLastError=true)]
    private static extern bool CloseHandle(IntPtr h);
    [DllImport("advapi32.dll", SetLastError=true)]
    private static extern bool OpenProcessToken(IntPtr p,uint access,out IntPtr token);
    [DllImport("advapi32.dll", SetLastError=true)]
    private static extern bool GetTokenInformation(IntPtr token,int cls,out int value,int length,out int returned);
    public static void RequireStandard(int pid) {
        const uint PROCESS_QUERY_LIMITED_INFORMATION=0x1000, TOKEN_QUERY=0x0008;
        const int TokenElevation=20;
        IntPtr p=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION,false,pid);
        if(p==IntPtr.Zero) throw new Win32Exception(Marshal.GetLastWin32Error(),"Could not verify disposable PostgreSQL process");
        try {
            IntPtr token;
            if(!OpenProcessToken(p,TOKEN_QUERY,out token))
                throw new Win32Exception(Marshal.GetLastWin32Error(),"Could not query PostgreSQL's process token");
            try {
                int elevated, bytes;
                if(!GetTokenInformation(token,TokenElevation,out elevated,sizeof(int),out bytes) || bytes!=sizeof(int))
                    throw new Win32Exception(Marshal.GetLastWin32Error(),"Unknown token elevation");
                using(var user=new WindowsIdentity(token)) {
                    var principal=new WindowsPrincipal(user);
                    if(user.IsSystem || elevated!=0 || principal.IsInRole(WindowsBuiltInRole.Administrator))
                        throw new InvalidOperationException("Refusing a privileged PostgreSQL backend");
                }
            } finally { CloseHandle(token); }
        } finally { CloseHandle(p); }
    }
}
'@
    }
    [PgKcacheLocalTokenAudit]::RequireStandard($ProcessId)
}
