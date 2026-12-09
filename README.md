# Forward2 Sync

[![Sync](https://github.com/QZLin/forward2/actions/workflows/sync.yml/badge.svg)](https://github.com/QZLin/forward2/actions/workflows/sync.yml)

This workflow synchronizes `main` with [QZLin/forward](https://github.com/QZLin/forward), which is extracted from CoreDNS and updated regularly. It pushes over HTTPS using `GITHUB_TOKEN` with `contents: write` permission. No SSH or deploy key is required.

The workflow first rebases `main` onto the latest upstream commit. If the rebase fails or leaves any unrenamed `forward` names, it rebuilds from that upstream commit, discarding downstream changes. Renaming covers all Git-tracked UTF-8 text files, including subdirectories, documentation, configuration, and metric names. It replaces the lowercase name `forward` with `forward2`, preserving identifiers such as `forward2`, `forwarder`, and `Forward`.

`go.mod` and `go.sum` are excluded from text replacement. Both sync paths match the upstream Git tree to a CoreDNS `plugin/forward` commit, use that commit's module files as the dependency baseline, and pin the corresponding CoreDNS version. The workflow then sets the module path, runs `go mod tidy` to remove unrelated dependencies and checksums, and commits the changes. If no matching CoreDNS commit exists, synchronization stops rather than guessing dependency versions.

The generated `forward2_sync_test.go` registers `forward2` in the CoreDNS directive list for standalone tests. Custom CoreDNS builds still register the plugin through `plugin.cfg`. The workflow runs `go test -mod=readonly ./...` before pushing `main` with `--force-with-lease`.

To run synchronization locally, use `bash .github/scripts/update.sh <destination-directory>` with a clean destination checkout. The rebuild path resets that checkout and removes untracked files.

Dependabot opens weekly GitHub Actions updates against `sync`. The auto-merge workflow enables squash merging for PRs authored by `dependabot[bot]` from this repository, subject to required checks and branch rules. Enable **Allow auto-merge** and **Allow squash merging** in the repository settings. Dependabot reads its configuration from the default branch, so that branch must also contain the Dependabot configuration.

Merges made with `GITHUB_TOKEN` do not trigger the push-based Sync workflow. Run Sync manually when you want to apply the updated workflow immediately.
