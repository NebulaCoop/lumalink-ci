# lumalink-ci

A GitHub Action that builds a [LumaLink](https://github.com/keepvaibin/lumalink) mod for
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
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
      - uses: NebulaCoop/lumalink-ci@v1
        with:
          mod: .   # the folder with luma.json
```

Each run then has the `.luma` as an artifact named `<id>-<version>`, a summary with the size of each platform's code,
and every problem `lumalink check` finds as an annotation on its file and line.

The mod can sit at the top of its repository: only what a `.luma` holds (`luma.json`, `layers/`, `code/`, `media/`,
`saves/`, `kit/`, `source/` and `tests/`) is built and packed, so `README.md`, `.github/` and the rest are left out.

Use `ubuntu-24.04` (or `ubuntu-24.04-arm`), not `ubuntu-latest`: that is Ubuntu 26.04 now, and the clang that comes
with LumaLink needs `libxml2.so.2`, which 26.04 dropped.

`@v1` is the newest 1.x release of this action: each release tag (`v1.2.0`) moves `v1` to it. Pin a release
(`@v1.2.0`) or a commit to stay on one.

### As a job of its own

The same build as a whole job, with the checkout done for you:

```yaml
jobs:
  build:
    uses: NebulaCoop/lumalink-ci/.github/workflows/build-mod.yml@v1
    with:
      mod: .
```

It takes the inputs below, `pack` as `true`/`false`, plus `runs-on` (default `ubuntu-24.04`), `ref` and `submodules`
for the checkout. Its outputs are `artifact-name`, `luma-file`, `mod-id`, `mod-version` and `lumalink-version`.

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
| `upload` | `true` | Keep the `.luma` (or the built folder) as the run's artifact. |
| `artifact-name` | `<id>-<version>` | The artifact's name. |
| `retention-days` | the repository's | How many days the artifact is kept. |

## Outputs

| Output | What it is |
|---|---|
| `luma-path` | The `.luma` on the runner (empty when `pack` is `false`), for later steps. |
| `luma-file` | Its file name. |
| `mod-path` | The built mod folder on the runner. |
| `artifact-name` | The artifact it was kept as (empty when `upload` is `false`). |
| `mod-id`, `mod-version` | From `luma.json`. |
| `lumalink-version` | The LumaLink it was built with. |

A release on each tag, with the `.luma` attached:

```yaml
name: Release

on:
  push:
    tags: ['v*']

jobs:
  release:
    runs-on: ubuntu-24.04
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v7
      - id: mod
        uses: NebulaCoop/lumalink-ci@v1
      - env:
          GH_TOKEN: ${{ github.token }}
          LUMA: ${{ steps.mod.outputs.luma-path }}
        run: gh release create "$GITHUB_REF_NAME" "$LUMA" --repo "$GITHUB_REPOSITORY" --generate-notes
```

## Mods that place game files

`lumalink pack` packs a mod only when every rule has been checked, and the rules on files that replace the game's own
(L302, L303, L804) need your imported game, which a public runner doesn't have. Such a mod still builds and checks
here, and those rules show as warnings. Either set `pack: false` to keep the built folder, or run the workflow on a
runner that has a `game.pak` and pass its path as `game`.

## How it is tested

`.github/workflows/test.yml` builds [the example mod](example/hello-mod) with this commit's action on every push and
pull request and each Monday: once with the latest LumaLink, packed, and once with LumaLink 1.0.1, unpacked, and
checks what callers get. The weekly run also tries `build-mod.yml`, which runs the released `v1`.

## Releases

Push a tag `v<major>.<minor>.<patch>` (`v1.0.0`). `.github/workflows/major-tag.yml` then points `v<major>` (`v1`) at
it, so everyone on `@v1` gets it. A pre-release tag (`v1.1.0-beta.1`) or an older one pushed later leaves `v1` where
it is.
