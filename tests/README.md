# Active checks

From the repository root, run the head geometry checks and the bike
lighting checks separately.

```sh
python -B -m unittest discover -s cat-head/tests
node tests/automated/validate_mvp_bike_patterns.js
```

The [earlier head tests](../archive/cat-head-2026/tests/README.md)
include known failures and require older CAD tooling and fixtures.
