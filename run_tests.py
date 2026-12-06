"""Runs every test_* function without needing pytest (handy if pip is blocked)."""
import importlib, sys, traceback
failed = 0
for mod in ("tests.test_cpm", "tests.test_app"):
    m = importlib.import_module(mod)
    for name in sorted(n for n in dir(m) if n.startswith("test_")):
        try:
            getattr(m, name)(); print("PASS", mod.split(".")[1], name)
        except Exception:
            failed += 1; print("FAIL", mod.split(".")[1], name); traceback.print_exc()
print("\nfailures:", failed); sys.exit(1 if failed else 0)
