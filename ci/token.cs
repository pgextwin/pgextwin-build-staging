// Read-only Windows process token inspection. Does not duplicate tokens or impersonate.
using System;
using System.Runtime.InteropServices;

public static class PlrLocalServiceToken {
  private const uint TOKEN_QUERY = 0x0008, PROCESS_QUERY_LIMITED_INFORMATION = 0x1000;
  private const int TokenUser = 1, TokenGroups = 2, TokenType = 8, TokenElevation = 20;
  private const int InsufficientBuffer = 122;
  private const int MaxBuffer = 1024 * 1024;

  [StructLayout(LayoutKind.Sequential)]
  internal struct Entry { public IntPtr Sid; public uint Attributes; }
  [StructLayout(LayoutKind.Sequential)]
  internal struct GroupsLayout { public uint Count; public Entry FirstGroup; }
  internal static readonly int GroupsOffset = (int)Marshal.OffsetOf<GroupsLayout>(nameof(GroupsLayout.FirstGroup));
  internal static readonly int EntrySize = Marshal.SizeOf<Entry>();

  [DllImport("kernel32.dll")] private static extern IntPtr GetCurrentProcess();
  [DllImport("kernel32.dll", SetLastError=true)]
  private static extern IntPtr OpenProcess(uint access, [MarshalAs(UnmanagedType.Bool)] bool inherit, int processId);
  [DllImport("kernel32.dll", SetLastError=true)]
  [return: MarshalAs(UnmanagedType.Bool)] private static extern bool CloseHandle(IntPtr handle);
  [DllImport("advapi32.dll", SetLastError=true)]
  [return: MarshalAs(UnmanagedType.Bool)] private static extern bool OpenProcessToken(IntPtr process, uint access, out IntPtr token);
  [DllImport("advapi32.dll", SetLastError=true, EntryPoint="GetTokenInformation")]
  [return: MarshalAs(UnmanagedType.Bool)] private static extern bool ReadScalar(IntPtr token, int cls, out int value, int len, out int required);
  [DllImport("advapi32.dll", SetLastError=true, EntryPoint="GetTokenInformation")]
  [return: MarshalAs(UnmanagedType.Bool)] private static extern bool ReadNative(IntPtr token, int cls, IntPtr data, int len, out int required);

  public sealed class Probe {
    public bool Pass { get; }
    public string Stage { get; }
    public int Win32 { get; }
    public string ManagedType { get; }
    internal Probe(bool pass, string stage, int win32=0, string managed="NONE") {
      Pass=pass; Stage=stage; Win32=win32; ManagedType=managed;
    }
  }
  private sealed class Fault : Exception {
    internal readonly string Stage;
    internal readonly int Code;
    internal Fault(string stage, int code=0) { Stage=stage; Code=code; }
  }
  internal enum Kind { Other, LocalService, Administrators }

  private static long Available(IntPtr buffer, int len, IntPtr pos) {
    if (len < 0) throw new Fault("INVALID_TOKEN_BUFFER");
    long delta = pos.ToInt64() - buffer.ToInt64();
    if (delta < 0 || delta > len) throw new Fault("SID_OUTSIDE_BUFFER");
    return len - delta;
  }
  internal static Kind ReadSid(IntPtr buffer, int len, IntPtr sid) {
    long n=Available(buffer,len,sid);
    if (n<8 || Marshal.ReadByte(sid,0)!=1) throw new Fault("SID_HEADER");
    int sub=Marshal.ReadByte(sid,1);
    if (sub>15 || 8+sub*4>n) throw new Fault("SID_SIZE");
    bool nt=Marshal.ReadByte(sid,7)==5;
    for(int i=2;i<7;i++) nt &= Marshal.ReadByte(sid,i)==0;
    if(!nt) return Kind.Other;
    if(sub==1 && Marshal.ReadInt32(sid,8)==19) return Kind.LocalService;
    if(sub==2 && Marshal.ReadInt32(sid,8)==32 && Marshal.ReadInt32(sid,12)==544) return Kind.Administrators;
    return Kind.Other;
  }
  internal static bool HasAdministrators(IntPtr buf, int len) {
    if(len<4) throw new Fault("GROUPS_HEADER");
    int count=Marshal.ReadInt32(buf);
    if(count==0) return false;
    if(count<0 || len<GroupsOffset || count>(len-GroupsOffset)/EntrySize) throw new Fault("GROUPS_SIZE");
    int minimum=GroupsOffset+count*EntrySize;
    bool result=false;
    for(int i=0;i<count;i++) {
      IntPtr sid=Marshal.ReadIntPtr(buf,GroupsOffset+i*EntrySize);
      if(Available(buf,len,sid)>len-minimum) throw new Fault("GROUPS_SID_OVERLAP");
      // Inspect every SID, including disabled and deny-only groups.
      result |= ReadSid(buf,len,sid)==Kind.Administrators;
    }
    return result;
  }
  private static T ReadBuffer<T>(IntPtr token, int cls, string label, Func<IntPtr,int,T> f) {
    bool ok=ReadNative(token,cls,IntPtr.Zero,0,out int needed);
    int er=Marshal.GetLastWin32Error();
    if(ok || er!=InsufficientBuffer || needed<4 || needed>MaxBuffer) throw new Fault(label+"_SIZE", er);
    IntPtr mem=Marshal.AllocHGlobal(needed);
    try {
      if(!ReadNative(token,cls,mem,needed,out int used)) throw new Fault(label+"_READ",Marshal.GetLastWin32Error());
      if(used<4 || used>needed) throw new Fault(label+"_LENGTH");
      return f(mem,used);
    } finally { Marshal.FreeHGlobal(mem); }
  }
  private static int ReadInt(IntPtr token,int cls,string stage) {
    if(!ReadScalar(token,cls,out int v,4,out int n)) throw new Fault(stage+"_READ",Marshal.GetLastWin32Error());
    if(n!=4) throw new Fault(stage+"_LENGTH");
    return v;
  }
  private static Probe Inspect(IntPtr process) {
    try {
      if(!OpenProcessToken(process,TOKEN_QUERY,out IntPtr token)) throw new Fault("OPEN_TOKEN",Marshal.GetLastWin32Error());
      try {
        if(ReadInt(token,TokenType,"TYPE")!=1) throw new Fault("NOT_PRIMARY");
        if(ReadInt(token,TokenElevation,"ELEVATION")!=0) throw new Fault("ELEVATED");
        Kind user=ReadBuffer(token,TokenUser,"USER",(p,n)=>{
          if(n<EntrySize) throw new Fault("USER_HEADER");
          IntPtr sid=Marshal.ReadIntPtr(p);
          if(Available(p,n,sid)>n-EntrySize) throw new Fault("USER_SID_OVERLAP");
          return ReadSid(p,n,sid);
        });
        if(user!=Kind.LocalService) throw new Fault("USER_NOT_LOCALSERVICE");
        if(ReadBuffer(token,TokenGroups,"GROUPS",HasAdministrators)) throw new Fault("ADMIN_GROUP_PRESENT");
        return new Probe(true,"VERIFIED");
      } finally { CloseHandle(token); }
    } catch(Fault e) { return new Probe(false,e.Stage,e.Code); }
      catch(Exception e) { return new Probe(false,"MANAGED",0,e.GetType().Name); }
  }
  public static Probe Current() {
    if(!OperatingSystem.IsWindows()) return new Probe(false,"NON_WINDOWS");
    return Inspect(GetCurrentProcess());
  }
  public static Probe OwnedPid(int id) {
    if(!OperatingSystem.IsWindows()) return new Probe(false,"NON_WINDOWS");
    if(id<1) return new Probe(false,"INVALID_PID");
    IntPtr p=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION,false,id);
    if(p==IntPtr.Zero) return new Probe(false,"OPEN_PROCESS",Marshal.GetLastWin32Error());
    try { return Inspect(p); } finally { CloseHandle(p); }
  }
}
