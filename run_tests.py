"""Run every test in one command.

With pytest installed this simply runs pytest, so parametrised cases and fixtures behave exactly
as they do on the command line. If pip is blocked and pytest is missing, it falls back to calling
every ``test_*`` function directly, which covers everything except the parametrised cases.
"""

import importlib
import inspect
import sys
import traceback

MODULES = (
    "tests.test_cpm",
    "tests.test_app",
    "tests.test_regressions",
    "tests.test_reviews",
    "tests.test_planner",
)


def with_pytest():
    try:
        import pytest
    except ImportError:
        return None
    return pytest.main(["-q", *[m.replace(".", "/") + ".py" for m in MODULES]])


def without_pytest():
    from tests import _mysql

    failed = 0
    skipped = 0
    for mod in MODULES:
        m = importlib.import_module(mod)
        for name in sorted(n for n in dir(m) if n.startswith("test_")):
            fn = getattr(m, name)
            if inspect.signature(fn).parameters:
                skipped += 1  # a parametrised test needs pytest to supply the cases
                continue
            try:
                _mysql.reset()
                fn()
                print("PASS", mod.split(".")[1], name)
            except Exception:
                failed += 1
                print("FAIL", mod.split(".")[1], name)
                traceback.print_exc()
    if skipped:
        print(f"\n{skipped} parametrised test function(s) need pytest: python -m pytest -q")
    print("\nfailures:", failed)
    return 1 if failed else 0


if __name__ == "__main__":
    code = with_pytest()
    sys.exit(without_pytest() if code is None else code)
