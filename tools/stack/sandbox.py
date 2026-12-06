"""Selective stand-ins for third-party packages the stack's processes import but never need.

tests/analyst/_stubs.py fakes a fixed list of packages whether or not they are installed. That is
right for the unit battery and wrong for the stack: on the box, with the real venv, the executor
must use the real pyarrow and plotly, and the web app the real SDKs. `install()` here installs
the same kind of stand-in, but only for packages that `importlib` cannot find, and reports what it
faked. On a full venv it installs nothing.
"""
import importlib.abc
import importlib.machinery
import importlib.util
import pickle
import sys
import types

CANDIDATES = ("pyarrow", "plotly", "tiktoken", "anthropic", "openai", "groq", "mistralai",
              "ollama", "stripe", "rdflib", "selenium", "newspaper", "pinecone", "sweatstack", "yfinance", "geopandas",
              "fitparse", "jose", "kaleido", "nbformat", "seaborn", "lxml_html_clean", "httpx", "transformers",
              # dotted: a partial `google` namespace package may exist without these
              "google.cloud", "google.genai", "google.generativeai", "google.oauth2", "google.auth", "google.api_core")


class _Mod(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        sub = _Mod(f"{self.__name__}.{name}")
        setattr(self, name, sub)
        return sub

    def __call__(self, *a, **k):
        return _Mod(self.__name__)

    def __iter__(self):
        return iter(())


class _Finder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def __init__(self, names):
        self.names = set(names)

    def find_spec(self, fullname, path=None, target=None):
        for name in self.names:
            if fullname == name or fullname.startswith(name + "."):
                return importlib.machinery.ModuleSpec(fullname, self)
        return None

    def create_module(self, spec):
        m = _Mod(spec.name)
        m.__path__ = []
        return m

    def exec_module(self, module):
        pass


def install(extra=()):
    """Fake every candidate package that is not installed. Returns the names faked."""
    import pandas  # noqa: F401  pandas probes pyarrow at import; let it see the real absence first
    missing = []
    for n in tuple(CANDIDATES) + tuple(extra):
        try:
            found = importlib.util.find_spec(n) is not None
        except (ModuleNotFoundError, ValueError):
            found = False
        if not found:
            missing.append(n)
    if missing:
        sys.meta_path.insert(0, _Finder(missing))
    parquet()
    return missing


PARQUET_MARK = b"PARQUET-STAND-IN\n"


def parquet():
    """Where pyarrow is absent, give pandas a stand-in for the parquet file: a frame written with to_parquet and read
    with read_parquet comes back whole - its values, its column types, its index. The lock of training mode saves the
    main table as parquet (docs/TRAINING_DESIGN.md, section 8); with this the lock, and a run on a locked dataset, can
    be tested on a machine without the engine. The file is a pickle behind a mark, written and read by the tests alone.
    With pyarrow installed nothing is touched. Returns whether the stand-in is in place."""
    import pandas as pd
    try:
        import pyarrow
        if isinstance(getattr(pyarrow, "__version__", None), str):
            return False
    except Exception:                                       # noqa: BLE001
        pass

    def to_parquet(self, path=None, *args, **more):
        held = PARQUET_MARK + pickle.dumps(self)
        if path is None:
            return held
        if hasattr(path, "write"):
            path.write(held)
        else:
            with open(path, "wb") as fh:
                fh.write(held)

    def read_parquet(path, *args, **more):
        if hasattr(path, "read"):
            held = path.read()
        else:
            with open(path, "rb") as fh:
                held = fh.read()
        if not held.startswith(PARQUET_MARK):
            raise ValueError("not a parquet file the stand-in wrote")
        return pickle.loads(held[len(PARQUET_MARK):])

    pd.DataFrame.to_parquet, pd.read_parquet = to_parquet, read_parquet
    return True
