-- pgauditlogtofile is loaded via shared_preload_libraries by the
-- build script (it refuses CREATE EXTENSION-time loading). pgAudit
-- itself is not installed in this smoke cluster, so an AUDIT: log
-- line is raised directly: that is exactly the emit_log_hook surface
-- pgauditlogtofile intercepts from pgAudit in production.
CREATE EXTENSION pgauditlogtofile;
SELECT 'extversion=' || extversion FROM pg_extension
 WHERE extname = 'pgauditlogtofile';
SELECT 'guc_log_directory=' || current_setting('pgaudit.log_directory');
SELECT 'guc_log_filename=' || current_setting('pgaudit.log_filename');
SELECT 'guc_log_format=' || current_setting('pgaudit.log_format');
SELECT 'guc_log_compression=' || current_setting('pgaudit.log_compression');
DO $$
BEGIN
  RAISE LOG 'AUDIT: SESSION,1,1,READ,SELECT,,,SELECT 1,<not logged>';
END
$$;
SELECT pg_sleep(3);
SELECT 'audit_file_exists=' ||
       (pg_stat_file(current_setting('data_directory') ||
                     '/auditlog/audit-smoke.log') IS NOT NULL);
SELECT 'audit_file_has_session=' ||
       (position('SESSION' in pg_read_file(
           current_setting('data_directory') ||
           '/auditlog/audit-smoke.log')) > 0);
SELECT 'audit_file_has_select=' ||
       (position('SELECT 1' in pg_read_file(
           current_setting('data_directory') ||
           '/auditlog/audit-smoke.log')) > 0);
