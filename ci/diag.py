"""Bounded evidence only. No raw stderr/server text, SQL, DSN, environment or path is published."""
import hashlib, re
from pathlib import Path
MAX=128*1024
H=lambda b:hashlib.sha256(b).hexdigest()
# Publish only fixed code labels, never arbitrary string captures.
RULES=[
 ('SERVER_CLOSED_CONNECTION',r'server closed the connection unexpectedly'),
 ('LOST_SERVER_CONNECTION',r'connection to server was lost|connection to server.+failed:.*closed'),
 ('POSTMASTER_RECOVERY',r'database system is in recovery mode|database system is not yet accepting connections'),
 ('PASSWORD_REJECTED',r'password authentication failed'),
 ('NO_PASSWORD',r'no password supplied|password is required|no password was provided'),
 ('HBA_REJECT',r'no pg_hba\.conf entry|pg_hba\.conf rejects'),
 ('CONNECTION_REFUSED',r'connection refused|actively refused'),
 ('NETWORK_OTHER',r'could not (?:receive|send) data|connection reset by peer|forcibly closed'),
 ('WORKER_EXIT',r'background worker .*exited with exit code|logical replication worker .* exited'),
 ('PROCESS_EXIT',r'(?:server|client backend|background worker|postgres) process .*?(?:was terminated|exited)'),
 ('POSTMASTER_RECYCLE',r'terminating any other active server processes|all server processes terminated; reinitializing'),
 ('TERMINATING_BACKEND',r'terminating connection due to (?:crash|administrator command)'),
 ('WORKER_CAPACITY',r'out of background worker slots|could not (?:start|register) background worker'),
 ('WAL_LEVEL',r'wal_level.*(?:logical|insufficient)'),
 ('SLOT_CAPACITY',r'all replication slots are in use|no free replication slots|maximum number of replication slots'),
 ('SLOT_EXISTS',r'replication slot .*already exists'),
 ('PLUGIN_DENIED',r'output plugin .*not (?:allowed|listed)|not listed in.*output_plugin_libraries'),
 ('PLUGIN_LOAD',r'could not (?:load library|access file).*pglogical|could not find function .* in file'),
 ('SQL_TIMEOUT',r'canceling statement due to statement timeout'),
 ('PRIVILEGE',r'permission denied|must be superuser|insufficient privilege'),
 ('FUNCTION_MISSING',r'function .* does not exist'),
 ('RELATION_MISSING',r'relation .* does not exist'),
 ('DSN_CONNECT',r'(?:could not|unable to) connect to (?:the )?(?:provider|subscriber|database|node)'),
 ('LOCAL_NODE',r'no local node|local node .*not found'),
 ('DB_NOT_FOUND',r'database .*does not exist'),
 ('FATAL_ONLY',r'\bFATAL:\s'),('ERROR_ONLY',r'\bERROR:\s'),('PANIC_ONLY',r'\bPANIC:\s')]
# No free-form strings in public output: preserve known English message words and punctuation;
# redact variable names, rows, file names, authentication material, DSNs and paths by default.
WORDS=set(("psql error fatal panic log warning server closed the connection unexpectedly this probably means that terminated abnormally before or while processing request "
 "database system is not yet accepting connections in recovery mode lost refused reset by peer administrator command terminating process exited with code exception "
 "failed could not connect to receive send data from on port role password authentication for no supplied was provided required hba entry host user "
 "replication slot does exist already exists logical provider subscriber local node background worker maximum number of are use out slots "
 "canceling statement due to timeout permission denied must be superuser access file load library specified module could found function relation "
 "other active processes all reinitializing signal broken pipe got invalid response received shared memory configuration parameter invalid value "
 "server process client backend startup walsender initialization request session terminated unexpectedly").split())
def first_words(b):
 s=b.decode('utf8','replace')
 match=re.search(r'\b(?:FATAL|ERROR|PANIC|LOG|WARNING):\s*(?:[0-9A-Z]{5}:\s*)?(.*)',s,re.I)
 if match:s=match[1]
 elif 'server closed the connection unexpectedly' not in s.lower():return None
 words=[w.lower() if w.lower() in WORDS else '?' for w in re.findall(r'[A-Za-z0-9_]+',s[:420])[:45]]
 return ' '.join(w for i,w in enumerate(words) if w!='?' or not i or words[i-1]!='?') or None
def events(buf):
 out=[]
 for b in buf.splitlines():
  if len(out)==15:break
  s=b.decode('utf8','replace')
  hit=next((k for k,p in RULES if re.search(p,s,re.I)),None)
  if not hit:continue
  # %e in PG logs; VERBOSITY=verbose in psql. Only accept proper SQLSTATE grammar.
  state=(re.match(r'^\[\d+\] ([0-9A-Z]{5}) (?:WARNING|LOG|ERROR|FATAL|PANIC):',s) or re.search(r'(?:FATAL|ERROR|PANIC):\s+([0-9A-Z]{5}):',s))
  # Only expose exact 32-bit Windows process status in a termination record. Never infer cause from it.
  status=re.search(r'(?:exception(?: code)?|exit code|status(?: code)?) (0x[0-9a-fA-F]{8})(?![a-zA-Z0-9])',s,re.I) if hit=='PROCESS_EXIT' else None
  out.append({'tag':hit,'state':state[1] if state else None,'winStatus':status[1].upper() if status else None,'publicPrimary':first_words(b),'lineSHA256':H(b)})
 return out
def report_bytes(raw):
 return {'bytes':len(raw),'sha256':H(raw),'events':events(raw)}
def section(path,start):
 p=Path(path)
 if not p.is_file():return {'available':False}
 with p.open('rb') as f:
  end=f.seek(0,2);s=max(0,min(start,end));f.seek(s);data=f.read(MAX)
 return dict(report_bytes(data),available=True,droppedAfter=end-s-len(data))
def check_identity(result,sysid,dbname):
 parts=result.strip().split('|')
 return (len(parts)==4 and parts[0]==sysid and re.fullmatch('[1-9][0-9]*',parts[1]) is not None
  and re.fullmatch('[0-9A-F]+/[0-9A-F]+',parts[2]) is not None and parts[3]==dbname)
