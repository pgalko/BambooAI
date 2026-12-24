"""The clients the adapters build. Every adapter that builds an OpenAI client, and the Ollama adapter, has its init()
run here: against the provider's own package where it is installed (the public CI, a full install), and against a
stand-in as strict as the package where it is not. The first lines of the output say which.

What it is for (2.10.1). The vLLM adapter made its timeout with the httpx library and gave it to the openai client.
That client has been built on httpx2 since its 3.0, and httpx2 refuses another library's timeout since its 2.17: on
a fresh install the client could not be built, and a run ended on its first turn with a TypeError. No suite built a
client, so the battery passed on the very versions that failed.

    python3 tests/analyst/test_adapter_clients.py
"""
import ast
import glob
import importlib
import importlib.metadata
import importlib.util
import os
import re
import sys
import tomllib
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, HERE]

# asked before _stubs answers for what is absent
REAL = {name: importlib.util.find_spec(name) is not None for name in ("openai", "ollama")}


def _plain(timeout):
    return timeout is None or isinstance(timeout, (int, float, tuple))


def _openai_stand_in():
    """The openai package as far as an adapter's init() goes, and as strict: a client with no key is refused, and so
    is a timeout that is neither plain (a number, None, a tuple) nor the package's own Timeout."""
    mod = types.ModuleType("openai")

    class Timeout:
        def __init__(self, *, connect, read, write, pool):
            self.connect, self.read, self.write, self.pool = connect, read, write, pool

    class OpenAI:
        def __init__(self, *, api_key=None, base_url=None, timeout=None, max_retries=2, default_headers=None):
            api_key = api_key or os.environ.get("OPENAI_API_KEY")
            if not api_key:
                raise mod.OpenAIError("Missing credentials")
            if not (_plain(timeout) or isinstance(timeout, Timeout)):
                raise TypeError(f"Invalid timeout: expected a number, None, a tuple or openai.Timeout, got {type(timeout)!r}")
            self.api_key, self.base_url, self.timeout, self.max_retries = api_key, base_url, timeout, max_retries

    mod.OpenAI, mod.Timeout, mod.NOT_GIVEN = OpenAI, Timeout, object()
    for name in ("OpenAIError", "APIError", "APIConnectionError", "APITimeoutError", "InternalServerError", "RateLimitError", "NotFoundError"):
        setattr(mod, name, type(name, (Exception,), {}))
    return mod


def _ollama_stand_in():
    """The ollama package as far as the adapter's init() goes: its client hands the timeout to the HTTP client under
    it, which here takes a plain one alone and reads a tuple as the HTTP libraries do: connect, read, write, pool."""
    mod = types.ModuleType("ollama")

    class Client:
        def __init__(self, host=None, timeout=None, headers=None):
            if not _plain(timeout):
                raise TypeError(f"Invalid timeout: expected a number, None or a tuple, got {type(timeout)!r}")
            four = (tuple(timeout) + (None, None))[:4] if isinstance(timeout, tuple) else (timeout,) * 4
            self._client = types.SimpleNamespace(timeout=types.SimpleNamespace(connect=four[0], read=four[1], write=four[2], pool=four[3]))

    mod.Client, mod.ResponseError = Client, type("ResponseError", (Exception,), {"status_code": None})
    return mod


import _stubs  # noqa: E402,F401  (fakes only what is absent)
for _name, _stand_in in (("openai", _openai_stand_in), ("ollama", _ollama_stand_in)):
    if not REAL[_name]:
        sys.modules[_name] = _stand_in()
import openai  # noqa: E402
from bambooai.models import resilience  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:300]}"))


def version(package):
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return "version unknown"


for _name in REAL:
    print(f"  the {_name} package: " + (f"the real one, {version(_name)}" if REAL[_name] else "a stand-in (it is not installed here)"))

KEYS = ("OPENAI_API_KEY", "OPENAI_ADMIN_KEY", "OPENROUTER_API_KEY", "XAI_API_KEY", "DEEPSEEK_API_KEY", "VLLM_API_KEY", "OLLAMA_API_KEY")
PLACES = ("REMOTE_VLLM", "REMOTE_OLLAMA", "OPENROUTER_SITE_URL", "OPENROUTER_APP_NAME")


def built(adapter, key=None):
    """The adapter's client, built with that one key in the environment and no other; or None and why not."""
    for name in KEYS + PLACES:
        os.environ.pop(name, None)
    if key:
        os.environ[key] = "k-test"
    try:
        return importlib.import_module(f"bambooai.models.{adapter}").init(), ""
    except Exception as exc:  # noqa: BLE001
        return None, repr(exc)


def four(timeout):
    return tuple(getattr(timeout, field, "absent") for field in ("connect", "read", "write", "pool"))


def address(client):
    return str(getattr(client, "base_url", "")).rstrip("/")


# ---- the vLLM adapter: the one client with a timeout in parts - the read unbounded, since a local model may be minutes
# before its first token
client, why = built("vllm_models")
check("vLLM: the client is built", client is not None, why)
timeout = getattr(client, "timeout", None)
check("vLLM: its timeout is made with the openai package's own class", isinstance(timeout, openai.Timeout), type(timeout))
check("vLLM: 30 seconds to connect, 120 to write, no limit on the read and on the pool", four(timeout) == (30.0, None, 120.0, None), four(timeout))
check("vLLM: no retries of the package's own (the dispatcher asks again), and localhost:8000/v1 where no server is named",
      getattr(client, "max_retries", None) == 0 and address(client) == "http://localhost:8000/v1", (getattr(client, "max_retries", None), address(client)))
for named in ("http://gpu-box:8000/v1", "http://gpu-box:8000/v1/", "http://gpu-box:8000", "http://gpu-box:8000/", "gpu-box:8000/"):
    for name in KEYS + PLACES:
        os.environ.pop(name, None)
    os.environ["REMOTE_VLLM"] = named
    named_client = importlib.import_module("bambooai.models.vllm_models").init()
    os.environ.pop("REMOTE_VLLM", None)
    check(f"vLLM: REMOTE_VLLM={named} gives the client http://gpu-box:8000/v1, the /v1 never doubled by a trailing slash",
          str(named_client.base_url).rstrip("/") == "http://gpu-box:8000/v1", str(named_client.base_url))
asked_again = getattr(sys.modules.get("bambooai.models.vllm_models"), "TRANSPORT_ERRORS", ())
check("vLLM: the four kinds of transport trouble the dispatcher asks again for are classes of the package",
      len(asked_again) == 4 and all(isinstance(kind, type) and issubclass(kind, Exception) for kind in asked_again), asked_again)

# ---- the adapters of hosted providers on the openai client: a plain number of seconds, and the client built with the
# provider's own key alone
for adapter, key, place in (("openai_models", "OPENAI_API_KEY", None),
                            ("openai_responses_models", "OPENAI_API_KEY", None),
                            ("openrouter_models", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1"),
                            ("grok_models", "XAI_API_KEY", "https://api.x.ai/v1"),
                            ("deepseek_models", "DEEPSEEK_API_KEY", "https://api.deepseek.com")):
    client, why = built(adapter, key)
    check(f"{adapter}: the client is built with {key} alone, and holds that key", getattr(client, "api_key", None) == "k-test", why or getattr(client, "api_key", None))
    held = (getattr(client, "timeout", "absent"), getattr(client, "max_retries", "absent"))
    check(f"{adapter}: its timeout is LLM_TIMEOUT as a plain number, its retries LLM_MAX_RETRIES", held == (resilience.LLM_TIMEOUT, resilience.LLM_MAX_RETRIES), held)
    if place:
        check(f"{adapter}: the client is for {place}", address(client) == place, address(client))

# ---- the Ollama adapter: the same four numbers, plain - the ollama client hands them to the HTTP library under it
client, why = built("ollama_models")
check("Ollama: the client is built", client is not None, why)
under = getattr(getattr(client, "_client", None), "timeout", None)
check("Ollama: 30 seconds to connect, 120 to write, no limit on the read and on the pool", four(under) == (30.0, None, 120.0, None), four(under))

# ---- the rule the fault broke, read in the source: no adapter makes a timeout with an HTTP library by its name
named = []
for path in sorted(glob.glob(os.path.join(ROOT, "bambooai", "models", "*.py"))):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    named += [f"{os.path.basename(path)}:{node.lineno}" for node in ast.walk(tree)
              if isinstance(node, ast.Attribute) and node.attr == "Timeout" and isinstance(node.value, ast.Name) and node.value.id in ("httpx", "httpx2")]
check("no adapter makes a timeout with an HTTP library by its name: a client is given its own package's, or plain numbers", not named, named)

# ---- the requirement: the openai package stays below its next major, in the two lists alike. 3.x is the major the
# suites run on; the one before changed the HTTP library under the client, which is how the fault came in.
with open(os.path.join(ROOT, "pyproject.toml"), "rb") as f:
    asked = [entry for entry in tomllib.load(f)["project"]["dependencies"] if re.match(r"openai\b", entry)]
with open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8") as f:
    asked += [line.strip() for line in f if re.match(r"openai\b", line)]
check("the openai package is asked for below its next major, 4, in pyproject.toml and in requirements.txt alike",
      len(asked) == 2 and asked[0] == asked[1] and "<4" in asked[0].split(","), asked)

# ---- the stand-in is as strict as the package where it stands in for it
if not REAL["openai"]:
    def refused(**given):
        try:
            openai.OpenAI(**given)
        except Exception:  # noqa: BLE001
            return True
        return False
    for name in KEYS:
        os.environ.pop(name, None)
    foreign = types.SimpleNamespace(connect=30.0, read=None, write=120.0, pool=None)
    check("the stand-in refuses a timeout made with another library, and a client with no key at all",
          refused(api_key="k-test", timeout=foreign) and refused(timeout=1.0) and not refused(api_key="k-test", timeout=1.0))

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
sys.exit(1 if n_fail else 0)
