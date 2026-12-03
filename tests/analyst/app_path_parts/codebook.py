# the codebook screen's routes (web_app/codebook_routes.py; docs/CONTEXT_DESIGN.md §7 S3, step 6) on the same test app: the book
# under storage/u1/context/codebook.json, seeded on the first read; a proposal confirmed with a rename, one merged, one declined,
# the version moving only on confirmed changes; the export/import round trip; a bad import and a bad decision refused with the reason
from analyst import codebook as _cb
_cv = _wc.get("/codebook")
check("route GET /codebook: the view of the user's book, seeded on first use - version 1, 36 codes, no proposals, the seed's six groups",
      _cv.status_code == 200 and _cv.get_json()["version"] == 1 and _cv.get_json()["counts"] == {"codes": 36, "proposed": 0, "used": 0} and [g["name"] for g in _cv.get_json()["groups"]] == _cb.seed_groups()
      and os.path.exists(os.path.join(os.getcwd(), "storage", "u1", "context", "codebook.json")), _cv.get_json() if _cv.status_code == 200 else _cv.status_code)
_cs = _fapp.user_path("storage")
_bk = _cb.load(_cs)
_bk, _ = _cb.add_proposals(_bk, [{"code": "heavy legs", "definition": "the legs feel heavy", "example": "C.2: the legs were heavy"}, {"code": "coach flag", "definition": "a private note to watch something", "example": "C.9: check the sleep log"},
                                 {"code": "spare", "definition": "a third proposal", "example": "C.11: spare"}], coder="x/coder-1")
_cb.save(_cs, _bk)
_cv = _wc.get("/codebook").get_json()
check("route GET /codebook with proposals waiting: three proposals first, each with its proposer and example; the count says so", [p["code"] for p in _cv["proposals"]] == ["heavy_legs", "coach_flag", "spare"] and _cv["counts"]["proposed"] == 3 and _cv["proposals"][0]["examples"] == ["C.2: the legs were heavy"] and _cv["proposals"][0]["proposed_by"] == "x/coder-1", _cv["proposals"])
_r = _wc.post("/codebook/confirm", json={"code": "heavy_legs", "rename_to": "Leg heaviness"})
check("route POST /codebook/confirm with a rename: the code confirmed under its normalised new name in the 'confirmed' group, the version 2, the answer the whole view",
      _r.status_code == 200 and _r.get_json()["version"] == 2 and _r.get_json()["counts"]["proposed"] == 2 and _r.get_json()["groups"][-1]["name"] == "confirmed" and _r.get_json()["groups"][-1]["codes"][0]["code"] == "leg_heaviness"
      and _cb.load(_cs)["version"] == 2 and "leg_heaviness" in _cb.active_codes(_cb.load(_cs)), _r.get_json())
_r = _wc.post("/codebook/confirm", json={"code": "coach_flag", "merge_into": "fatigue"})
check("route POST /codebook/confirm with a merge: the proposal leaves the book, the target unchanged, the version 3", _r.status_code == 200 and _r.get_json()["version"] == 3 and [p["code"] for p in _r.get_json()["proposals"]] == ["spare"] and _r.get_json()["counts"]["codes"] == 37, _r.get_json().get("version"))
_bad = [({"code": "nothing"}, "there is no proposal named nothing"), ({"code": "spare", "rename_to": "fatigue"}, "the book already has a code named fatigue"), ({"code": "spare", "merge_into": "nothing"}, "nothing is not a code of the book to merge into"), ({"code": "spare", "rename_to": " "}, "the new name is empty"), ({"code": "spare", "rename_to": ""}, "the new name is empty"), ({"code": "spare", "merge_into": ""}, "no code chosen to merge into")]
check("route POST /codebook/confirm refused with the reason: an unknown proposal, a taken name, a merge target the book lacks, an empty name or no target chosen (a blank key is not a plain confirmation); the version stays 3",
      all(_wc.post("/codebook/confirm", json=j).status_code == 400 and _wc.post("/codebook/confirm", json=j).get_json()["error"] == e for j, e in _bad) and _cb.load(_cs)["version"] == 3, [_wc.post("/codebook/confirm", json=j).get_json() for j, e in _bad])
_r = _wc.post("/codebook/decline", json={"code": "spare"})
check("route POST /codebook/decline: the proposal leaves the book, the version does not move (a decline is not a confirmed change); declining it again is refused with the reason",
      _r.status_code == 200 and _r.get_json()["version"] == 3 and _r.get_json()["counts"]["proposed"] == 0 and _wc.post("/codebook/decline", json={"code": "spare"}).status_code == 400 and _wc.post("/codebook/decline", json={"code": "spare"}).get_json()["error"] == "there is no proposal named spare", _r.get_json().get("counts"))
_ex = _wc.get("/codebook/export")
_exj = json.loads(_ex.get_data(as_text=True))
check("route GET /codebook/export: the stored book as a JSON download named by its version", _ex.status_code == 200 and _ex.mimetype == "application/json" and _ex.headers["Content-Disposition"] == 'attachment; filename="codebook_v3.json"' and _exj["version"] == 3 and len(_exj["codes"]) == 37, _ex.headers.get("Content-Disposition"))
import io as _io
_r = _wc.post("/codebook/import", data={"file": (_io.BytesIO(_ex.get_data()), "codebook_v3.json")}, content_type="multipart/form-data")
check("route POST /codebook/import of the export: the book replaced by its own copy, the version one more than the greater of the two (4)", _r.status_code == 200 and _r.get_json()["version"] == 4 and _r.get_json()["counts"]["codes"] == 37 and _cb.load(_cs)["version"] == 4, _r.get_json())
_r = _wc.post("/codebook/import", data={"file": (_io.BytesIO(b'{"codes": [{"code": "a"}]}'), "bad.json")}, content_type="multipart/form-data")
_r2 = _wc.post("/codebook/import", data={"file": (_io.BytesIO(b"not json"), "bad.json")}, content_type="multipart/form-data")
_v_bad = _cb.load(_cs)["version"]
_r3 = _wc.post("/codebook/import", json={"version": 9, "codes": [{"code": "only", "definition": "the one code", "status": "seeded"}]})
check("route POST /codebook/import refused with the reason (a code without a definition; a file that is not JSON), the book untouched; a JSON body imports too (version 10)",
      _r.status_code == 400 and _r.get_json()["error"] == "the code a has no definition" and _r2.status_code == 400 and _r2.get_json()["error"] == "the file is not JSON" and _v_bad == 4
      and _r3.status_code == 200 and _r3.get_json()["version"] == 10 and _r3.get_json()["counts"]["codes"] == 1 and _r3.get_json()["groups"] == [{"name": "other", "codes": [{"code": "only", "definition": "the one code", "status": "seeded", "uses": 0}]}], (_r.get_json(), _r2.get_json(), _r3.get_json()))
for _m in ("auth", "auth.supabase_client", "app"): sys.modules.pop(_m, None)

# the v1 replay and edit-and-run are retired with step 4 (docs/ROUTINES_DESIGN.md S10, 2026-10-11): the replay routes and
# chain_replay_utils are gone, /query takes no user_code or dataset mappings and seeds no chain with a script, and
# pd_agent_converse has no user_code or replay parameter - a routine's run is how a chain runs again
import inspect as _insp
_app_src = open(os.path.join(ROOT, "web_app", "app.py"), encoding="utf-8").read()
check("retired (S10): replay_routes.py and chain_replay_utils.py are gone and app.py neither imports nor registers them",
      not os.path.exists(os.path.join(ROOT, "web_app", "replay_routes.py")) and not os.path.exists(os.path.join(ROOT, "web_app", "chain_replay_utils.py"))
      and "replay_bp" not in _app_src and "chain_replay_utils" not in _app_src)
check("retired (S10): /query reads no user_code or dataset_mappings and carries neither canned sentence",
      "user_code" not in _app_src and "dataset_mappings" not in _app_src and "User manually edited your code" not in _app_src and "User updated the data in the datasets" not in _app_src)
_sig = _insp.signature(B.BambooAI.pd_agent_converse).parameters
check("retired (S10): pd_agent_converse has no user_code or replay parameter and the question is never seeded with code",
      "user_code" not in _sig and "replay" not in _sig and "supplied this code to run first" not in _insp.getsource(B.BambooAI.pd_agent_converse), list(_sig))
# the analyst's ideas path and the Explore tab are retired with next questions (2.8, docs/ARCHITECT_DESIGN.md §2.7): /query reads no level,
# the instance and the session have no ideas run, and an answer is sent without the flag that made it an Explore page
from bambooai.web_output_manager import WebOutputManager as _WOM
check("retired (2.8): /query reads no branching_cv and sends no canned question, pd_agent_converse takes no ideas, neither the instance nor the session has an ideas run, and display_results takes no explore",
      "branching_cv" not in _app_src and "User requested variations" not in _app_src and "ideas" not in _sig and not hasattr(B.BambooAI, "_ideas_run") and not hasattr(B.Session, "ideas")
      and "explore" not in _insp.signature(_WOM.display_results).parameters, list(_sig))
