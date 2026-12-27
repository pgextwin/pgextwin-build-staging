# Extension Authoring Guide for Windows

This guide provides practical recommendations for upstream PostgreSQL extension authors who want their extensions to build cleanly on Windows and remain straightforward to verify and distribute through **pgextwin**.

## Windows Portability Checklist

- **Explicit symbol exports**: Annotate public C entry points with `PGDLLEXPORT` (and `PG_MODULE_MAGIC` / `PG_FUNCTION_INFO_V1`) so Windows DLL linkers export symbols reliably.
- **Avoid POSIX-only assumptions**: Guard Unix-specific headers, `fork()`, POSIX path separators, or GNU-only compiler extensions behind portable abstractions or PostgreSQL's own portability helpers.
- **Avoid hard-coded Unix paths**: Use PostgreSQL configuration and path helpers rather than hard-coding `/tmp` or Unix directory separators.

## Release Hygiene and Metadata Clarity

- **Immutable version tags**: Publish clean, tagged source releases with matching version numbers in the `.control` file and SQL script filenames.
- **Explicit license and notices**: Include a clearly named `LICENSE` (or `COPYING`) file and any required third-party `NOTICE` files at the repository root. Unclear or conflicting license headers prevent catalog inclusion (`HOLD`).
- **Clear dependency declarations**: Document required PostgreSQL major versions (`15`–`19`), `requires` entries in `.control`, and any external shared libraries needed at build or runtime.

## Smoke Testing and Upstream Coordination

- Provide a minimal, deterministic SQL smoke test (for example, `CREATE EXTENSION` followed by a lightweight query) so Windows build pipelines can verify runtime loading without external network dependencies.
- To request catalog review or report Windows packaging issues once public channels open, follow `{{CONTRIBUTING_GUIDE_URL}}` and `{{ISSUE_TRACKER_URL}}`.

## Related Guides

- Custom extension packaging overview: `{{CUSTOM_PACKAGING_GUIDE_URL}}`
- Extensibility and external wrapper patterns: `{{EXTENSIBILITY_PLUGIN_GUIDE_URL}}`
- Licensing and third-party notice requirements: `{{LICENSING_GUIDE_URL}}`
- Contributing to pgextwin: `{{CONTRIBUTING_GUIDE_URL}}`
