# Repeatable Rush checks

Use Python 3 and the Luau CLI. Place `luau` and `luau-compile` on PATH, or set `LUAU_BIN` for the rules runner and pass `--compiler` to package validation.

Run from the repository root:

```text
python tools/build_release.py
python tools/validate_package.py --compiler /path/to/luau-compile
python tests/server_rules_tests.py
```

The build runs **133 analytic map/physics checks**. Package validation runs **73 checks** when the compiler is available, including all eleven source files. The rule/profile harness runs **108 checks** using current production modules and deterministic service doubles. Its generated harness/report go into ignored `.test-output/`. The portable runner only changes the original QA script's file locations and Luau executable discovery.

Native Studio automation and private logs are not included in this repository. [TESTING.md](../docs/TESTING.md) distinguishes the retained native report from these repeatable offline checks.
