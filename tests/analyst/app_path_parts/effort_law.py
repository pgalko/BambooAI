
# ---- the effort law for an effort-scale model with reasoning-off seats (2026-09-10, DeepSeek V4.1 Flash)
from bambooai.models import openrouter_models as om
M = "deepseek/deepseek-v4.1-flash"
def body(effort, style, efforts=None, model=M):
    om.set_reasoning_style(style); om.set_reasoning_efforts(efforts)
    return om._reasoning_body(model, [model], effort, 16000, style=style)
vocab = ["none", "low", "medium", "high", "xhigh"]
check("effort law: on the budget path high, xhigh and max all clamp to the same 8,000-token budget (why the word alone changes nothing)",
      body("high", None) == body("xhigh", None) == body("max", None) == {"max_tokens": 8000}, (body("high", None), body("xhigh", None)))
check("effort law: an effort-word entry sends the word itself; max snaps to the declared top (xhigh)",
      body("high", "effort", vocab) == {"effort": "high"} and body("xhigh", "effort", vocab) == {"effort": "xhigh"} and body("max", "effort", vocab) == {"effort": "xhigh"})
check("effort law: a DECLARED none stays none (the utility seats stay reasoning-off); an undeclared none still goes to the floor",
      body("none", "effort", vocab) == {"effort": "none"} and body("none", "effort", ["low", "high", "max"], model="z-ai/glm-5.3") == {"effort": "low"})
om.set_reasoning_style(None); om.set_reasoning_efforts(None)
