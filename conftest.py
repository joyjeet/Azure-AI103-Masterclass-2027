import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src" / "python"))


def pytest_ignore_collect(collection_path, config):
    """Debugging scenarios (exercises/chNN/debug and solutions/chNN/debug) run only when a debug folder or file is
    named on the command line, for example `python -m pytest -q exercises/ch06/debug`. This keeps the recorded
    counts of `python -m pytest -q solutions/chNN` and `exercises/chNN` unchanged. The broken files in
    exercises/chNN/debug fail their checks on purpose until the learner fixes them."""
    if collection_path.name != "debug" or not collection_path.is_dir():
        return None
    base = Path(config.invocation_params.dir)
    for arg in config.args:
        requested = (base / arg.split("::")[0]).resolve()
        if requested == collection_path or collection_path in requested.parents:
            return None
    return True
