# Repeatable Rush checks

Use Python 3 and the Luau CLI. Place `luau` and `luau-compile` on PATH, or set `LUAU_BIN` for the rules runner and pass `--compiler` to package validation.

Run from the repository root:

```text
python tools/build_release.py
python tools/validate_package.py --compiler /path/to/luau-compile
python tests/server_rules_tests.py
```

For Rush 0.11.4, the build runs **133 analytic map/physics checks**. Package validation runs **74 checks** when the compiler is available, including all eleven source files. The rule/profile harness runs **122 checks** using current production modules and deterministic service doubles. Its generated harness/report go into ignored `.test-output/`. The portable runner only changes the original QA script's file locations and Luau executable discovery.

These **329 offline checks** cover rules, analytic geometry and package structure; they do not replace a Studio playthrough or a player study. Native Studio automation and private logs are not included in this repository. [TESTING.md](../docs/TESTING.md) distinguishes the two retained 22 November Studio runs from the 10 December publication checks and explains the public report's display-name redactions.
