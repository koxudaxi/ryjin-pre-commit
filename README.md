# ryjin-pre-commit

A [pre-commit](https://pre-commit.com) hook for [ryjin](https://github.com/koxudaxi/ryjin).

It installs ryjin from its prebuilt wheels on PyPI, so it needs no Rust toolchain and no build. Each
tag of this repository pins the ryjin release of the same version.

```yaml
repos:
  - repo: https://github.com/koxudaxi/ryjin-pre-commit
    rev: v0.5.12
    hooks:
      - id: ryjin
```

The hook passes staged Python files to `ryjin --affected`. When invoked from pre-commit's isolated
hook environment, ryjin automatically prefers your project's `./.venv` interpreter so project
dependencies and `pytest` plugins remain available. It exits `0` immediately when no tests are
affected or when semantic AST early cutoff finds no runtime change.

Pass extra flags in `args` (for example `args: [--cold, -x]` or `args: [--llm]`). To run the full
suite on every commit instead of only affected tests, override `entry: ryjin` and set
`pass_filenames: false`.

`pre-commit autoupdate` moves `rev` to the newest ryjin release. This repository is updated
automatically when ryjin publishes a release to PyPI.

See the [ryjin documentation](https://ryjin.koxudaxi.dev/) for CLI options and configuration.
