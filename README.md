# lumalink-ci

A reusable GitHub Actions workflow that builds a [LumaLink](https://github.com/keepvaibin/lumalink) mod for
[Nebula](https://github.com/keepvaibin/nebula). It installs the latest LumaLink release, then runs
`lumalink build`, `lumalink check` and `lumalink pack`, and keeps the `.luma` as the run's artifact. One Linux runner
builds the mod's code for every platform Nebula loads mods on (Windows, Linux, macOS and Android).

## Use it

Add `.github/workflows/build.yml` to your mod's repository:

```yaml
name: Build

on:
  push:
  pull_request:
  workflow_dispatch:

jobs:
  build:
    uses: NebulaCoop/lumalink-ci/.github/workflows/build-mod.yml@main
    with:
      mod: .   # the folder with luma.json
```

Each run then has the `.luma` as an artifact named `<id>-<version>`, a summary with the size of each platform's code,
and every problem `lumalink check` finds as an annotation on its file and line.

The mod can sit at the top of its repository: only what a `.luma` holds (`luma.json`, `layers/`, `code/`, `media/`,
`saves/`, `kit/`, `source/` and `tests/`) is built and packed, so `README.md`, `.github/` and the rest are left out.

## Inputs

All of them are optional.

| Input | Default | What it does |
|---|---|---|
| `mod` | `.` | The mod folder (the one with `luma.json`), relative to the repository. |
| `lumalink-version` | `latest` | The LumaLink release to build with: `latest`, or a version such as `1.0.1`. |
| `lumalink-repository` | `keepvaibin/lumalink` | The repository whose releases LumaLink Setup is downloaded from. |
| `target` | LumaLink's newest | The game target, as `lumalink --target` takes it (`nebula-2.0` or `2.0`). |
| `mods` | none | A folder of the mods this mod needs (folders and `.luma` files), relative to the repository. |
| `game` | none | A `game.pak` already on the runner. Only a mod that places game files needs it, to pack. |
| `pack` | `true` | Pack the `.luma`. With `false`, the built mod folder is the artifact instead. |
| `artifact-name` | `<id>-<version>` | The artifact's name. |
| `retention-days` | the repository's | How many days the artifact is kept. |
| `runs-on` | `ubuntu-24.04` | The runner: Linux x64 or ARM64 (LumaLink's Linux Setup is used). Not Ubuntu 26.04 (`ubuntu-latest`): the clang LumaLink comes with needs `libxml2.so.2`, which 26.04 dropped. |
| `ref` | the run's commit | The commit, branch or tag to build. |
| `submodules` | `false` | Check out submodules too (`true` or `recursive`). |

## Outputs

`artifact-name`, `luma-file` (the `.luma`'s file name in the artifact, empty when `pack` is `false`), `mod-id`,
`mod-version` and `lumalink-version` (the LumaLink it was built with).

A release on each tag, with the `.luma` attached:

```yaml
name: Release

on:
  push:
    tags: ['v*']

jobs:
  build:
    uses: NebulaCoop/lumalink-ci/.github/workflows/build-mod.yml@main

  release:
    needs: build
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: ${{ needs.build.outputs.artifact-name }}
      - env:
          GH_TOKEN: ${{ github.token }}
          LUMA: ${{ needs.build.outputs.luma-file }}
        run: gh release create "$GITHUB_REF_NAME" "$LUMA" --repo "$GITHUB_REPOSITORY" --generate-notes
```

## Mods that place game files

`lumalink pack` packs a mod only when every rule has been checked, and the rules on files that replace the game's own
(L302, L303, L804) need your imported game, which a public runner doesn't have. Such a mod still builds and checks
here, and those rules show as warnings. Either set `pack: false` to keep the built folder, or run the workflow on a
runner that has a `game.pak` and pass its path as `game`.

## How it is tested

`.github/workflows/test.yml` builds [the example mod](example/hello-mod) on every push and pull request and each
Monday: once with the latest LumaLink, packed, and once with LumaLink 1.0.1, unpacked, and checks what callers get.
