"""Run the REAL web app (web_app/app.py) as a local process.

    python3 tools/stack/webapp_launcher.py --port 5001 --orchestrator-port 5056 \
        --workdir /tmp/bamboo_stack/webapp --scenario field_trial

No production file changes. What is replaced, in this process only, before app.py is imported:
  * the Auth0 token check: auth.auth_handler.validate_auth0_token accepts the fixed token the
    browser stand-in sends ('local-token') as user auth0|localuser; ensure_user_exists is a no-op;
  * the model provider: tools/stack/harness_models.py is registered as
    bambooai.models.vllm_models, and the local LLM_CONFIG_template.json seats every agent on it
    ("provider": "vllm"), so the app's own ModelManager, log manager, cost accounting and
    streaming all run for real over a scripted analyst;
  * OpenRouter's client: the Web Search seat stays on OpenRouter, as the template has it, and runs for
    real - the seat, the dispatcher, the adapter, the log with the search's fee - over a client that
    answers its one request with the scenario's reply, in OpenRouter's shape (no key, no network).
  * the speech service: the Dictation seat stays as the template has it too, and a take runs for real - the route,
    the seat, the log with the take's cost - up to the one request, which is answered here with the scenario's
    words; what the request held is written to dictation_takes.jsonl in the working directory, for the walk.
  * Supabase: tools/stack/fake_supabase.py, an in-memory store seeded with one free-tier user,
    behind the app's own client code (env SUPABASE_* point at it). Stripe stays unconfigured. The orchestrator is the fake at --orchestrator-port; the executor behind it is real.

Environment the app reads (same names as /etc/bambooai/*.env on the box): AUTH_MODE, AUTH0_*,
FLASK_SECRET, ORCHESTRATOR_API_URL, EXECUTION_MODE=api, SYNTHESIS_INFOGRAPHIC.
The working directory holds LLM_CONFIG_template.json, config/, storage/, logs/, temp/ - the
app's cwd-relative layout, as under gunicorn on the box.
"""
import argparse
import base64
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TOKEN = "local-token"
USER_SUB = "auth0|localuser"
HARNESS_MODEL = "harness/analyst-sim"


def local_template(workdir):
    """The real template with every seat on the scripted provider (the tier budgets untouched) - but for Web Search
    and Dictation, which stay as the template seats them: on OpenRouter, whose client and whose speech service are
    the ones scripted here (0335, 0370)."""
    src = json.load(open(os.path.join(ROOT, "web_app", "LLM_CONFIG_template.json"), encoding="utf-8"))
    seat = {"model": HARNESS_MODEL, "provider": "vllm", "reasoning_effort": "medium", "max_tokens": 16000}
    for key in ("free_agent_configs", "cost_agent_configs", "performance_agent_configs", "max_agent_configs"):
        for a in src.get(key, []):
            if a.get("agent") not in ("Web Search", "Dictation"):
                a["details"] = dict(seat)
    src.setdefault("model_properties", {})[HARNESS_MODEL] = {
        "capability": "reasoning", "multimodal": "true", "templ_formating": "text",      # reads pictures: the plot the person asks about rides along
        "reasoning_style": "effort", "reasoning_efforts": ["low", "medium", "high"],
        "prompt_tokens": 0.001, "completion_tokens": 0.004}          # USD per 1K tokens: a run costs cents, like the real seats
    path = os.path.join(workdir, "LLM_CONFIG_template.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(src, fh, indent=2)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=5001)
    ap.add_argument("--orchestrator-port", type=int, default=5056)
    ap.add_argument("--workdir", default=os.path.join("/tmp", "bamboo_stack", "webapp"))
    ap.add_argument("--scenario", default="field_trial")
    ap.add_argument("--fresh", action="store_true", help="wipe the working directory first (config, storage)")
    ap.add_argument("--compute", choices=("orchestrator", "direct", "local"), default="orchestrator")
    ap.add_argument("--executor-port", type=int, default=5055)
    ap.add_argument("--edition", choices=("hosted", "local"), default="hosted",
                    help="hosted: Auth0 and Supabase stand-ins as on the box; local: the self-hosted edition for real - "
                         "AUTH_MODE=single, no Supabase, no Auth0 (docs/OSS_DESIGN.md)")
    a = ap.parse_args()

    if a.fresh and os.path.isdir(a.workdir):
        shutil.rmtree(a.workdir)
    os.makedirs(a.workdir, exist_ok=True)
    local_template(a.workdir)
    os.chdir(a.workdir)

    os.environ.update({
        "AUTH_MODE": "auth0" if a.edition == "hosted" else "single", "AUTH0_DOMAIN": "local.test", "AUTH0_CLIENT_ID": "local", "AUTH0_API_AUDIENCE": "local",
        "BAMBOO_USER": "local", "BAMBOO_LEVEL": "performance",
        "OPENROUTER_API_KEY": "stack-search-key",      # search is on where its seat's provider has a key (D28); the client below answers, not OpenRouter
        "FLASK_SECRET": "local-stack-secret",
        "EXECUTION_MODE": "local" if a.compute == "local" else "api",
        "SYNTHESIS_INFOGRAPHIC": os.environ.get("SYNTHESIS_INFOGRAPHIC", "false"),
        "STREAM_HEARTBEAT_SECONDS": "5",
    })
    for k in ("STRIPE_SECRET_KEY", "ORCHESTRATOR_API_URL", "EXECUTOR_API_BASE_URL"):
        os.environ.pop(k, None)
    if a.compute == "orchestrator":
        os.environ["ORCHESTRATOR_API_URL"] = f"http://127.0.0.1:{a.orchestrator_port}"
    elif a.compute == "direct":
        os.environ["EXECUTOR_API_BASE_URL"] = f"http://127.0.0.1:{a.executor_port}"     # one executor, as a docker run would be
    # the app asks Intervals.icu whose a key is when it is saved (2026-10-30): the stack's fake answers; without one (the
    # local kernel, no fake APIs) a dead port, so no walk ever reaches the real service with a made-up key
    os.environ["INTERVALS_API_BASE_URL"] = (os.environ.get("STACK_FAKE_APIS", "").rstrip("/") or "http://127.0.0.1:9") + "/api/v1"
    sys.path[:0] = [ROOT, os.path.join(ROOT, "delve"), os.path.join(ROOT, "web_app"), HERE]
    import sandbox
    try:
        import plotly  # noqa: F401
    except ImportError:                       # the on-disk stand-in serves this process and its kernel subprocesses
        sys.path.insert(0, os.path.join(HERE, "fakepkgs"))
        os.environ["PYTHONPATH"] = os.path.join(HERE, "fakepkgs") + os.pathsep + os.environ.get("PYTHONPATH", "")
    faked = sandbox.install()                 # only packages that are not installed; nothing on a full venv
    if a.edition == "hosted":
        # the Supabase stand-in (tools/stack/fake_supabase.py): the app's own client code builds it from these
        os.environ.update({"SUPABASE_URL": "http://supabase.local", "SUPABASE_KEY": "local", "SUPABASE_SERVICE_ROLE_KEY": "local",
                           "LLM_CONFIG_ENCRYPTION_KEY": "local-stack",
                           "STACK_USAGE_JOURNAL": os.path.join(a.workdir, "usage_rows.jsonl")})     # the stand-in's usage rows as written, for the walk (2026-10-31)
        import fake_supabase
        sys.modules["supabase"] = fake_supabase
    else:
        # the local edition: nothing stands in for Supabase; the app's own local answers are what is tested.
        # STACK_STRAY_SUPABASE=1 leaves hosted-looking keys IN the environment (a .env lying next to the app,
        # as found on the dev box on 2026-09-14): single mode must still never call out.
        if os.environ.get("STACK_STRAY_SUPABASE") == "1":
            os.environ.update({"SUPABASE_URL": "http://supabase.stray", "SUPABASE_KEY": "stray", "SUPABASE_SERVICE_ROLE_KEY": "stray"})
            import fake_supabase
            fake_supabase.RPC.clear()                          # any call would now fail loudly, as it did on the box
            sys.modules["supabase"] = fake_supabase
        else:
            for k in ("SUPABASE_URL", "SUPABASE_KEY", "SUPABASE_SERVICE_ROLE_KEY"):
                os.environ.pop(k, None)
        os.environ["LLM_CONFIG_ENCRYPTION_KEY"] = "local-stack"

    # the SweatStack SDK: the index route iterates ss.Metric, which the generic stub cannot do
    import enum
    import types
    ss = types.ModuleType("sweatstack")
    ss.Metric = enum.Enum("Metric", {n: n for n in ("power", "speed", "heart_rate", "cadence", "duration", "lactate", "rpe", "notes")})
    ss.Sport = enum.Enum("Sport", {n: n for n in ("cycling", "running")})          # string-valued, as the SDK's enums are
    ss.Client = lambda *a, **k: None
    sys.modules["sweatstack"] = ss

    # the scripted analyst, under an existing provider name (the dispatch table is fixed)
    import harness_models
    scenario = harness_models.load(a.scenario)
    sys.modules["bambooai.models.vllm_models"] = harness_models

    # the Auth0 check, for the browser stand-in's fixed token (hosted edition only; single mode needs none)
    import auth.auth_handler as ah
    if a.edition == "hosted":
        def validate(token):
            if token != TOKEN:
                raise ValueError("not the local stack's token")
            return {"sub": USER_SUB, "email": "local@stack", "name": "Local Stack"}
        ah.validate_auth0_token = validate
        ah.ensure_user_exists = lambda payload: None

    # OpenRouter's client, for the Web Search seat: its one request is answered with the scenario's reply
    import bambooai.models.openrouter_models as openrouter
    reply = getattr(scenario, "SEARCH_REPLY", {"choices": [{"message": {"content": "Nothing was found."}}], "usage": {"server_tool_use": {"web_search_requests": 1}}})

    class SearchClient:
        chat = property(lambda self: self)
        completions = property(lambda self: self)

        def create(self, **request):
            tools = (request.get("extra_body") or {}).get("tools") or []
            if [t.get("type") for t in tools] != ["openrouter:web_search"] or request.get("stream"):
                raise RuntimeError(f"the stack's OpenRouter client answers the Web Search seat's request only, not {sorted(request)} with tools {tools}")
            return reply
    openrouter.init = lambda api_keys=None: SearchClient()

    # the speech service, for the Dictation seat: its one request is answered with the scenario's words - as if a take
    # of 140 seconds - and what the request held is kept for the walk (not the recording: its size)
    import bambooai.dictation as dictation
    takes = os.path.join(a.workdir, "dictation_takes.jsonl")

    def speech(key, body):
        audio = body.get("input_audio") or {}
        with open(takes, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"key": key, "model": body.get("model"), "format": audio.get("format"), "bytes": len(base64.b64decode(audio.get("data") or "")), "fields": sorted(body)}) + "\n")
        return 200, {"text": getattr(scenario, "DICTATED", "Nothing was said."), "usage": {"seconds": 140.0, "cost": 0.00042}}
    dictation.send = speech

    import app as webapp                                     # the real web_app/app.py
    from werkzeug.serving import make_server
    print(f"[webapp] real app ({a.edition} edition, compute {a.compute}); scenario {a.scenario}; workdir {a.workdir}; orchestrator {os.environ.get('ORCHESTRATOR_API_URL')}; "
          f"port {a.port}; faked packages: {faked or 'none'}", flush=True)
    make_server("127.0.0.1", a.port, webapp.app, threaded=True).serve_forever()


if __name__ == "__main__":
    main()
