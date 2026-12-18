---
name: deploy
description: Release Badger Trek - tag vX.Y.Z so the release workflow builds and publishes binaries and the NuGet tool, mirror the release to the downloads container, and publish the regenerated website pages.
disable-model-invocation: true
argument-hint: "[version, default: <Version> in Directory.Build.props]"
---

# Release Badger Trek

Releases the version in `Directory.Build.props` (or `$ARGUMENTS` if given; it must equal that file). One build
is published everywhere: the GitHub release workflow builds the binaries, nuget.org gets the tool from the same
run, `build/mirror-release.sh` copies those exact files to the Azure downloads container, and the website is
regenerated from them so its SHA-256 hashes match. Never upload a local `build/publish.sh` build for a tag.

Steps 3 onwards publish things that cannot be taken back (a nuget.org version is permanent). Do steps 1-2, show
the user the summary, and continue only after they confirm. Stop and report on any failure; do not retry a
publish step blindly.

## 1. Preflight (this repo)

- On `main`, nothing uncommitted except `.claude/`: `git status --short`.
- `VERSION` (call it V) agrees in `Directory.Build.props` `<Version>` and `docs/website/build.py` `VERSION`.
- `docs/website/pages.py` `releases()` has a section for V describing what changed; `RELEASE_DATE` in
  `build.py` is right.
- Tag `vV` does not exist locally or on origin: `git tag -l vV`, `git ls-remote --tags origin vV`.
- `gh release view vV` fails (no release yet) and https://api.nuget.org/v3-flatcontainer/badger.trek/index.json
  does not list V.
- `dotnet test` passes. The SQL Server and PostgreSQL tests need Docker running (Testcontainers); on Windows,
  `TREK_TEST_SQLSERVER` can point at a LocalDB instance instead. If any skip, say so.
- `az account show` works and shows `brock@lonebadger.tech` (needed by the mirror step; the downloads storage
  account is in the "Azure subscription" subscription). If not, ask the user to run `az login`.
- `gh auth status` works (the website step pushes to and merges in `lonebadger-tech/badger-platform`, where the site lives in `sites/lonebadger`).

## 2. Summary for the user

Show V, the commits since the previous tag (`git log --oneline $(git describe --tags --abbrev=0)..main`), and
what will happen: push tag vV (release workflow: tests, binaries, nuget.org, GitHub release), mirror
to the downloads container, website update and deploy. Ask to proceed.

## 3. Check main passed CI

`main` only changes through PRs, and CI runs on the PR (not on pushes to `main`): check the PR that last merged
into `main` passed (`gh pr list --state merged --base main --limit 1`, then `gh pr checks <number>`).

## 4. Tag and release

```bash
git tag -a vV -m "Badger Trek V"
git push origin vV
gh run list --workflow release.yml --limit 1
gh run watch <id> --exit-status        # run in the background; takes ~4 minutes
```

Then check:
- `gh release view vV --json assets -q '.assets[].name'` lists the 8 platform archives
  (osx-arm64, osx-x64, linux-x64, linux-arm64, linux-musl-x64, win-x64, win-arm64, portable), the nupkg and SHA256SUMS.
- nuget.org lists V (indexing can take several minutes; check again rather than republish).

## 5. Mirror to the downloads container

```bash
build/mirror-release.sh V
curl -sf -o /dev/null -w "%{http_code}\n" https://lonebadgerdownloads.blob.core.windows.net/badger-trek/vV/SHA256SUMS
```

The script downloads the GitHub release into `artifacts/`, checks SHA256SUMS, and uploads. Leave `artifacts/` in
place: the website build reads sizes and hashes from it.

## 6. Website

The pages live in badger-platform, `sites/lonebadger/site/badger-trek/` (www.lonebadger.tech). The user runs
`/update-website badger-trek V release` themselves (the account-wide skill; never start it for them). It regenerates
the pages with `docs/website/build.py`, opens a PR in badger-platform, merges it (which deploys), watches the deploy
and checks the live pages. Run it from this repo after step 5, so `artifacts/SHA256SUMS` is in place. Before it
commits, spot-check that the download page shows V and the hashes from `artifacts/SHA256SUMS`. After it finishes,
check https://www.lonebadger.tech/badger-trek/releases/ shows V and one download link returns 200.

If the skill isn't available on this machine, do it by hand (with the user's go-ahead): in a worktree of
badger-platform off `origin/main`, run `python3 <this repo>/docs/website/build.py <worktree>/sites/lonebadger/site`,
commit `sites/lonebadger/site/badger-trek`, open a PR into `main` and merge it.

## 7. Report

The release URL, the nuget.org version, the mirror URL, the website PR and deploy (and whether it is live), and
anything that was skipped or still pending.
