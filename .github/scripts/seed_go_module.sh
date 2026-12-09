#!/usr/bin/env bash
# Run inside the destination checkout, before go mod tidy.
set -euo pipefail

upstream=${1:?Expected the QZLin/forward commit}
forward_tree=$(git rev-parse "$upstream^{tree}")
baseline_dir=$(mktemp -d)
trap 'rm -rf -- "$baseline_dir"' EXIT

# A split repository preserves the plugin directory's Git tree. Match that
# tree rather than guessing a release from dates or using today's master.
git clone --bare --filter=blob:none --single-branch \
  https://github.com/coredns/coredns.git "$baseline_dir/coredns"
coredns_commit=''
while IFS= read -r candidate; do
  candidate_tree=$(git --git-dir="$baseline_dir/coredns" rev-parse "$candidate:plugin/forward")
  if [[ $candidate_tree == "$forward_tree" ]]; then
    coredns_commit=$candidate
    break
  fi
done < <(git --git-dir="$baseline_dir/coredns" log --format=%H HEAD -- plugin/forward)

if [[ -z $coredns_commit ]]; then
  echo 'No CoreDNS commit matches the upstream forward tree; refusing to guess dependency versions.' >&2
  exit 1
fi

echo "CoreDNS dependency baseline: $coredns_commit"
git --git-dir="$baseline_dir/coredns" show "$coredns_commit:go.mod" > "$baseline_dir/go.mod"
git --git-dir="$baseline_dir/coredns" show "$coredns_commit:go.sum" > "$baseline_dir/go.sum"

# Resolve a canonical tag/pseudo-version outside either module. Pin CoreDNS
# itself because the extracted plugin imports packages from that module.
mkdir "$baseline_dir/resolver"
coredns_version=$(
  cd -- "$baseline_dir/resolver"
  GOWORK=off go list -m -f '{{.Version}}' "github.com/coredns/coredns@$coredns_commit"
)
cp -- "$baseline_dir/go.mod" go.mod
cp -- "$baseline_dir/go.sum" go.sum
go mod edit -module=github.com/qzlin/forward2 \
  "-require=github.com/coredns/coredns@$coredns_version"
