# Administrator recheck for both clean candidates

Keep cutover on hold. On 27 December 2026 at 06:14 JST, Muse checked 62/62 API surfaces. 47 were readable and 15 returned HTTP 403. All 80 app assignments remain unknown. The 60 from #1102 are still unresolved, and #1186 adds 20 across the clean pair.

| GET surface | Readable | Forbidden |
| --- | ---: | ---: |
| Organization Actions policies and names | 0 | 5 |
| Installed apps | 1 | 0 |
| Installation repository lists | 0 | 10 |
| Repository IDs | 8 | 0 |
| Environment lists | 8 | 0 |
| Repository secret and variable names | 16 | 0 |
| Environment secret and variable names | 14 | 0 |
| Total | 47 | 15 |

Each distinct endpoint counts once across pages. The five core repositories including build staging account for 34 readable repository and environment endpoints. The other three staging repositories add 12. All ten apps use selected access. That mode alone cannot establish membership.

| Repository | Environments | Repository secrets / variables | Environment secrets / variables |
| --- | ---: | ---: | ---: |
| build | 5 | 1 / 2 | 5 / 2 |
| catalog | 2 | 1 / 3 | 0 / 0 |
| build-clean-candidate | 0 | 0 / 0 | 0 / 0 |
| catalog-clean-candidate | 0 | 0 / 0 | 0 / 0 |
| Each of the four staging repositories | 0 | 0 / 0 | 0 / 0 |

Zero counts cover direct inventories only. Organization visibility is unknown. See [manifest.json](manifest.json) for names by scope, repository IDs, installation IDs, the full app-by-repository matrix under apps → assignments and the GET paths under http. Null means unreadable. No secret or variable values are recorded.

## Before cutover

The pgextwin administrator owns every step. Use read-only access and record the time, reviewer and discrepancies.

1. For each repository run `gh api repos/pgextwin/NAME --jq .id` and match the manifest. Confirm build candidate 1512723678 and catalog candidate 1512723737. Resolve any identity drift before comparing access.
2. Read the three orgs/pgextwin/actions/permissions paths in the manifest with `gh api PATH`. Compare enabled repositories, allowed actions, workflow token defaults and PR approval policy with the approved plan. Check selected lists when applicable. Document any inapplicable policy from its parent setting.
3. For every secrets or variables path use `gh api --paginate PATH --jq '.secrets[].name'` or `gh api --paginate PATH --jq '.variables[].name'` respectively. Refresh environment lists with `gh api --paginate repos/pgextwin/NAME/environments --jq '.environments[].name'`. Include new environments. In organization Settings → Secrets and variables → Actions, verify each name's repository visibility. Compare required names, reviewers and deployment branch restrictions with the legacy scopes and approved candidate requirements. Document each intentional omission.
4. Refresh orgs/pgextwin/installations with pagination. For each installation use organization Settings → GitHub Apps → Configure → Repository access. Match installation ID and every selected repository to the IDs in step 1. Alternatively use the corresponding user/installations path with an authorized app user credential and `gh api --paginate PATH --jq '.repositories[].id'`. Require a complete list before marking an ID excluded. Leave partial or forbidden results unknown.
5. Record included or excluded for every cell and reconcile with approved access requirements. Keep the gate open until all cells are verified and all policy and scope gaps have an administrator disposition. Do not save settings during verification.

Run `python3 test_offline.py` in this directory to verify the snapshot without network access.
