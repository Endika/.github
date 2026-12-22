# .github

Default community health files for all my repositories.

GitHub falls back to this repo for any file a repository does not define itself,
so `FUNDING.yml` here puts the Sponsor button on every repo at once. A repo that
needs something different just adds its own copy.

## Reusable workflows

The CI and release workflows my repositories share live in `.github/workflows/`.
A repository calls them at the moving major tag, so a compatible change here
reaches every repository at once:

```yaml
jobs:
  ci:
    uses: Endika/.github/.github/workflows/web-ci.yml@v1
```

| Workflow | What it does |
| --- | --- |
| `web-ci.yml` | `npm run` format:check, lint, type:check, knip, test:coverage (so the repository's thresholds apply) and build, all required in every repository (build can be turned off with input `build: false` where there is nothing to build); mutation tests the logic a pull request changes (inputs `mutation-include` and `mutation-exclude`, one regular expression per line, say which files; a changed test counts through the source it is named after or, without one, through its imports), incrementally: a re-run on the same branch tests only the mutants whose code or tests changed, and starts over when the dependencies or the test config change; commitlint with the repository's own config; gitleaks over the pull request's commits; optional e2e (input `e2e`); dependency review; one `all-green` job to require |
| `web-deploy.yml` | Builds with the repository's `VITE_*` secrets (`secrets: inherit`) and deploys to GitHub Pages |
| `release-please.yml` | Opens the release pull request with the `RELEASE_PLEASE_TOKEN` PAT and sets it to auto-merge |
| `flipper-ci.yml` | For the Flipper apps: `make linter` and `make format-check`, the `.fap` built against the stable firmware API (logged in the run summary), and the host tests run once under Mull, failing on any surviving mutant; one `all-green` job to require |
| `flipper-fap-release.yml` | Builds the `.fap` a release ships and attaches it to the release (input `tag_name`) |
| `codeql.yml` | CodeQL with the security-and-quality queries, without building (input `language`) |
| `dependabot-auto-merge.yml` | Auto-merges Dependabot's minor and patch updates (call it from `pull_request_target`) |
| `delete-closed-pr-branch.yml` | Deletes a pull request's branch once it is closed |

Every merge to `main` goes through release-please: it tags `v1.x.y` and moves `v1`.
A breaking change (`feat!:`) starts `v2`, and repositories move to it when they choose.
