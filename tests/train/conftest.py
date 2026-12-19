import importlib.util

# Training tests need torch (the `train` extra). CI installs only `serve` + `api`, so skip them there.
collect_ignore_glob = ["test_*.py"] if importlib.util.find_spec("torch") is None else []
