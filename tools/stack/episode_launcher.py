"""Run `bambooai episode` with the scripted analyst in the vLLM adapter's place.

    python3 tools/stack/episode_launcher.py TASKS --task ID --out DIR ...      (the arguments of `bambooai episode`)

The batch (bambooai/runner.py) starts every episode as a process of its own: `python -m bambooai.cli episode ...`. A
test of the batch needs the scripted provider in each of those processes, as the web app gets it from
webapp_launcher.py: this registers harness_models.py as bambooai.models.vllm_models, loads the scenario
(STACK_SCENARIO, field_trial unless it says another) and then runs the module as `python -m` does, with its own
arguments. A test points the runner at this file (runner.EPISODE). No production file changes.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, "delve"), HERE]
import sandbox  # noqa: E402

try:
    import plotly  # noqa: F401
except ImportError:                       # the on-disk stand-in serves this process and its kernel subprocesses
    sys.path.insert(0, os.path.join(HERE, "fakepkgs"))
    os.environ["PYTHONPATH"] = os.path.join(HERE, "fakepkgs") + os.pathsep + os.environ.get("PYTHONPATH", "")
sandbox.install()                         # only packages that are not installed; nothing on a full venv

import harness_models  # noqa: E402

harness_models.load(os.environ.get("STACK_SCENARIO", "field_trial"))
sys.modules["bambooai.models.vllm_models"] = harness_models

sys.argv = ["bambooai", "episode", *sys.argv[1:]]
runpy.run_module("bambooai.cli", run_name="__main__", alter_sys=True)
