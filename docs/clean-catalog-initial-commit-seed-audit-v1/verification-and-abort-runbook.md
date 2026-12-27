# Clean Catalog Initial Commit — Read-Only Re-Verification & Abort Runbook

## 1. Mandatory Abort Guard (Do Not Overwrite)
`pgextwin/catalog-clean-candidate` (ID `1512723737`, `private: true`) is **NO LONGER EMPTY**.
Its `main` branch already points to the parentless root commit:

- **Commit SHA**: `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- **Parents**: `0`
- **Pushed**: `2026-12-27T00:59:27Z` (`2026-12-27 09:59:27 JST`)
- **Tree**: `57` blobs, `+12093 / -0`, `0` forbidden paths

**ABORT RULE**: Before any script or operator ever attempts an initial-commit push to `pgextwin/catalog-clean-candidate`, run the preflight check below. If `branches` is non-empty (currently `main` at `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`), **STOP IMMEDIATELY** — do NOT run `git init`, do NOT push a second root commit, and do NOT force-push.

## 2. Read-Only Re-Verification Commands (`gh api`)
```bash
# 2.1 Verify repository metadata & visibility
gh api repos/pgextwin/catalog-clean-candidate \
  --jq '{full_name, id, private, default_branch, pushed_at}'

# 2.2 Verify main HEAD is the parentless root commit
gh api repos/pgextwin/catalog-clean-candidate/commits/0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7 \
  --jq '{sha, parents: (.parents | length), author: .commit.author.name, date: .commit.committer.date, subject: (.commit.message | split("\n")[0]), stats}'

# 2.3 Verify 0 tags and 0 open PRs
gh api repos/pgextwin/catalog-clean-candidate/tags --jq 'length'
gh api "repos/pgextwin/catalog-clean-candidate/pulls?state=open" --jq 'length'

# 2.4 Verify 57 blobs and 0 forbidden paths
gh api "repos/pgextwin/catalog-clean-candidate/git/trees/0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7?recursive=1" \
  --jq '[.tree[] | select(.type=="blob") | .path] | {blob_count: length, forbidden: [.[] | select(test("workflow|\\.github/|catalog-latest|current\\.json|secret|token|staging|private|\\.sig|\\.asc"; "i"))]}'

# 2.5 Verify site/data/not-included.json matches #1073 29-item public projection
gh api "repos/pgextwin/catalog-clean-candidate/contents/site/data/not-included.json?ref=0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7" \
  --jq '.content' | base64 -d | sha256sum
# Expected: 9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c
```

## 3. Clean Pair Status Summary
- `pgextwin/build-clean-candidate` (ID `1512723678`, private): parentless root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`
- `pgextwin/catalog-clean-candidate` (ID `1512723737`, private): parentless root commit `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- Both clean-pair repositories now have verified parentless root commits (`Step 5: 0/1 -> 1/1`).
