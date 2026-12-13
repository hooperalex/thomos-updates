#!/usr/bin/env bash
# Run inside the release-docs workflow in a clean checkout of main.
set -euo pipefail
repo=hooperalex/thomos-updates
[[ ${GITHUB_ACTIONS:-} == true && ${GITHUB_REPOSITORY:-} == "$repo" ]]
work=$(mktemp -d)
export GH_PROMPT_DISABLED=1
export GIT_AUTHOR_NAME="github-actions[bot]" GIT_COMMITTER_NAME="github-actions[bot]"
export GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com"
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
gh auth setup-git
gh api "repos/$repo/releases/latest" > "$work/latest.json"
tag=$(jq -r .tag_name "$work/latest.json")
[[ $tag =~ ^v[1-9][0-9]*$ ]]
gh api --paginate "repos/$repo/releases?per_page=100" | jq -s 'add | sort_by(.published_at) | reverse' > "$work/releases.json"
gh release download "$tag" -R "$repo" -p release.json -p release.sig -D "$work"
openssl dgst -sha256 -verify src/voice-release.pem -signature "$work/release.sig" "$work/release.json"
jq -e --arg tag "$tag" '("v"+(.version|tostring))==$tag' "$work/release.json"
python3 -B tools/release_docs.py "$work/latest.json" "$work/releases.json" "$work/render"
git clone --quiet "https://github.com/$repo.wiki.git" "$work/wiki"
cp "$work/render/wiki/"*.md "$work/wiki/"
git -C "$work/wiki" add -- '*.md'
git -C "$work/wiki" diff --cached --check
git add -- README.md USB-START.md guide/README.md guide/FILES.md demo/start.html docs/index.html docs/create.html 'Open display demo.html'
git diff --cached --check
[[ $(gh api "repos/$repo/releases/latest" --jq .tag_name) == "$tag" ]] || { echo 'A newer release is pending'; exit 0; }
if ! git diff --cached --quiet; then
  git commit -m "Refresh the ThomOS guides for $tag"
  git push origin HEAD:main
fi
if ! git -C "$work/wiki" diff --cached --quiet; then
  git -C "$work/wiki" commit -m "Publish the ThomOS $tag guides"
  git -C "$work/wiki" push origin HEAD:master
fi
# Only documentation attachments are eligible. Never modify signed files or disk images.
for file in USB-START.md "$work/render/ThomOS-$tag-Handbook.html"; do
  name=$(basename "$file")
  old=$(jq -r --arg name "$name" '.assets[]|select(.name==$name)|.digest' "$work/latest.json")
  sum="sha256:$(sha256sum "$file" | cut -d' ' -f1)"
  if [[ "$old" != "$sum" ]]; then
    gh release upload "$tag" -R "$repo" "$file" --clobber
  fi
done
# A GITHUB_TOKEN commit alone does not start the branch-based Pages build.
if [[ $(gh api "repos/$repo/pages/builds/latest" --jq .commit) != "$(git rev-parse HEAD)" ]]; then
  gh api -X POST "repos/$repo/pages/builds" --silent
fi
echo "Published $tag documentation at https://github.com/$repo/wiki" >> "$GITHUB_STEP_SUMMARY"
