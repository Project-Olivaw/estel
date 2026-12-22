# estel-sim

The model ESTEL's control was designed on. Python 3.12 with [uv](https://docs.astral.sh/uv/).

```sh
uv run estel report        # the numbers: poles, gains, margins, the test scenarios
uv run estel codegen       # firmware/estel-params/src/generated.rs and fixtures/*.json
uv run estel plots         # docs/images/*.png
uv run pytest              # the tests
```

It reads `../hardware/params.toml` and `../hardware/cad/mass.toml` and nothing else. The maths is
in [`../docs/derivations/`](../docs/derivations/); each test names the equation it checks.
Guide: [`../docs/05-simulate.md`](../docs/05-simulate.md).
