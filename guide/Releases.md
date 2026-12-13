# Publishing documentation

[Run or inspect the publisher](https://github.com/hooperalex/thomos-updates/actions/workflows/release-docs.yml) · [Public Wiki](https://github.com/hooperalex/thomos-updates/wiki)

Publish a stable GitHub release called `vNUMBER` from the tested source revision. Attach the matching signed `release.json` and `release.sig` to the draft before publishing. For USB releases attach both `ThomOS-vNUMBER-x86_64-UEFI.img` and its `.sha256` file. Add a **Highlights** heading with short bullet points in the release notes. The first three eligible bullets appear in the README and Wiki.

The GitHub Action follows the latest stable release. Editing an older release cannot roll the guides back. A draft, prerelease or bare tag does not announce an update. An app-only release keeps the last complete USB download. To publish docs again after a correction, use **Run workflow** on main. If another Action publishes a release with GITHUB_TOKEN, call this reusable workflow from the publishing workflow after upload. GitHub suppresses most follow-up events from its own token.

## Where to edit

- Write changes in USB-START.md, TEMPLATES.md, CONTRIBUTING.md and guide/. The release markers in README.md and guide/README.md are generated. Keep those markers intact.
- Update the screenshots and version-specific evidence in guide/VERIFY.md when a build is tested. New releases never inherit a test claim automatically.
- Maintain the reviewed code map separately. The publisher rebuilds its file index and checks links. It does not infer new behaviour from commits or change the revision of the map.
- The sidebar, home page and renderer live in tools/wiki.py. Edit generated pages through the repository. Matching Wiki pages are replaced on the next publication. Other Wiki pages are left alone.
- The offline handbook embeds the setup pictures. Only the handbook and USB-START.md release attachments are managed by the documentation workflow. The signed app and USB image stay untouched.

## Checks

Run `python3 -B tests/test_release_docs.py` and `python3 -B tests/check_docs.py`. The publisher verifies the signed release and version before pushing. If a run fails, inspect the failed step, fix the source or missing assets, then rerun it. Never add private signing keys to the workflow.
