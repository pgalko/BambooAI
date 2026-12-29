# ---- the app's smaller paths: what DATA says of auxiliary files, the pricing preflight, the output manager's events ----
import json as _json, queue as _queue
from bambooai.web_output_manager import WebOutputManager
_om = WebOutputManager(); _om.output_queue = _queue.Queue()
# auxiliary files in DATA (2026-10-07): described with their first rows; without a primary they are the data
os.chdir(tempfile.mkdtemp())                    # an earlier check removed the working directory the constructor writes logs/ into
_auxdir = tempfile.mkdtemp(); _laps = os.path.join(_auxdir, "laps.csv"); _ath = os.path.join(_auxdir, "athletes.csv")
pd.DataFrame({"athlete": ["a", "b", "c"], "pace": [3.5, 3.6, 3.4]}).to_csv(_laps, index=False)
pd.DataFrame({"athlete": ["a", "b"], "nation": ["ETH", "KEN"]}).to_csv(_ath, index=False)
_ba = B.BambooAI(df=None, df_id=None, user_id="u1", auxiliary_datasets=[_laps, _ath])
_desc = _ba._dataset_description()
check("DATA with auxiliary files and no primary: says df is not defined and the files are the data, then each file's path and first rows (a run had read '(no dataset attached)' and nothing more)",
      _desc.startswith("No primary dataset is attached: `df` is not defined and DS has nothing to load.") and "AUXILIARY FILES (read them with pandas" in _desc
      and f"Path: {_laps}" in _desc and f"Path: {_ath}" in _desc and "ETH" in _desc and "3.5" in _desc, _desc[:600])
_bb = B.BambooAI(df=pd.DataFrame({"x": [1, 2]}), df_id=None, user_id="u1", auxiliary_datasets=[_ath])
_desc2 = _bb._dataset_description()
check("DATA with a primary and an auxiliary file: the frame first, then the auxiliary block with the file's rows",
      _desc2.startswith("`df`: 2 rows x 1 columns") and "AUXILIARY FILES" in _desc2 and f"Path: {_ath}" in _desc2 and "KEN" in _desc2, _desc2[-400:])
check("DATA with nothing attached says so and that df is not defined", B.BambooAI(df=None, df_id=None, user_id="u1")._dataset_description()
      == "(no dataset attached: `df` is not defined and DS has nothing to load; the question stands on its own, or on the documents below if any are attached)")
# the context (2026-10-13, docs/CONTEXT_DESIGN.md §3.4): the context file's rows never enter DATA - the columns and the count do, and the map
_ctx = os.path.join(_auxdir, "context_notes_20260615_to_20261013.csv")
pd.DataFrame([{"id": "C.1", "kind": "activity_message", "date": "2026-09-01", "time": "08:10", "end_date": "", "activity_id": "a1", "event_id": "", "source_id": "1", "author_id": "i1", "author_name": "Me", "author_role": "subject", "private": False, "lang": "", "text": "legs heavy today, cut it short", "text_en": "", "chars": 30},
              {"id": "C.2", "kind": "activity_message", "date": "2026-09-01", "time": "09:00", "end_date": "", "activity_id": "a1", "event_id": "", "source_id": "2", "author_id": "c9", "author_name": "Coach", "author_role": "coach", "private": False, "lang": "", "text": "take tomorrow easy", "text_en": "", "chars": 18},
              {"id": "C.3", "kind": "status", "date": "2026-10-05", "time": "", "end_date": "2026-10-07", "activity_id": "", "event_id": "13", "source_id": "13", "author_id": "i1", "author_name": "", "author_role": "subject", "private": False, "lang": "", "text": "SICK: cold", "text_en": "", "chars": 10},
              {"id": "C.4", "kind": "day_note", "date": "2026-10-09", "time": "", "end_date": "", "activity_id": "", "event_id": "15", "source_id": "15", "author_id": "c9", "author_name": "", "author_role": "coach", "private": True, "lang": "", "text": "watch motivation", "text_en": "", "chars": 16}]).to_csv(_ctx, index=False)
_bc = B.BambooAI(df=pd.DataFrame({"x": [1, 2]}), df_id=None, user_id="u1", auxiliary_datasets=[_ath, _ctx])
_desc3 = _bc._dataset_description()
check("DATA with a context file: its entry is the path, the columns and the row count - no passage text in the head - and the map follows: the span, the passages by kind with authors, the roles, private entries, the months, the closing sentence",
      f"Path: {_ctx}" in _desc3 and "Columns: id, kind, date, time, end_date, activity_id" in _desc3 and "Rows: 4 (the rows are passages: read them with CTX" in _desc3
      and "legs heavy today" not in _desc3 and "CONTEXT (the words written beside the data; in the kernel as CTX; files " in _desc3
      and "2026-09-01 to 2026-10-09: 4 passages — activity_message 2 (subject 1, coach 1); status 1 (SICK 1); day_note 1." in _desc3
      and "authors: subject 2, coach 2; private entries 1; by month Sep 2, Oct 2." in _desc3 and "A plan_note is dated the day it was planned for, not the day it was written." in _desc3 and "A passage is cited as" not in _desc3 and "KEN" in _desc3, _desc3[-1200:])
# a kind whose every passage opens with an upper-case token is tallied by it (2026-10-18: a race's priority lived only in
# `status` passages the map had counted as "status 36"); a kind of prose with the odd capital at the start is not
from analyst.context import context_map as _cmap
_st = [{"id": f"C.{i}", "kind": k, "date": "2026-09-21", "author_role": r, "private": False, "lang": "", "text": t}
       for i, (k, r, t) in enumerate([("status", "coach", "RACE_A: Worlds ITT"), ("status", "coach", "RACE_A: Worlds RR"), ("status", "subject", "RACE_A: EM TT"),
                                      ("status", "subject", "RACE_C: Cup"), ("status", "coach", "SEASON_START: 2026"), ("status", "subject", "SICK"),
                                      ("status", "subject", "HOLIDAY: Spain\nback on the 9th"), ("status", "coach", "TARGET: CTL 80"),
                                      ("activity_message", "subject", "OK legs fine"), ("activity_message", "coach", "legs heavy"),
                                      ("tag", "subject", "VO2"), ("tag", "subject", "heat session")], 1)]
_map_st = _cmap(pd.DataFrame(_st))
check("the map tallies a kind whose every passage opens with an upper-case token - the calendar's category, as written - most first, at most six and the rest counted; a kind of prose is not tallied, its occasional capital included",
      "status 8 (RACE_A 3, RACE_C 1, SEASON_START 1, SICK 1, HOLIDAY 1, TARGET 1); activity_message 2 (subject 1, coach 1); tag 2." in _map_st
      and "status 9 (RACE_A 3, RACE_C 1, SEASON_START 1, SICK 1, HOLIDAY 1, TARGET 1, … (1 more))" in _cmap(pd.DataFrame(_st + [dict(_st[0], id="C.99", text="INJURED: knee")])), _map_st)
_cp_rows = [{"id": "C.1", "kind": "plan_note", "date": "2026-09-01", "author_role": "coach", "private": False, "lang": "", "text": "a" * 90, "activity_id": "", "activity_date": "", "copy_of": ""},
            {"id": "C.2", "kind": "activity_note", "date": "2026-09-01", "author_role": "subject", "private": False, "lang": "", "text": "a" * 90, "activity_id": "a1", "activity_date": "2026-09-01", "copy_of": "C.1"},
            {"id": "C.3", "kind": "activity_note", "date": "2026-09-03", "author_role": "subject", "private": False, "lang": "", "text": "a" * 90, "activity_id": "a2", "activity_date": "2026-09-03", "copy_of": "C.1"},
            {"id": "C.4", "kind": "activity_message", "date": "2026-09-04", "author_role": "subject", "private": False, "lang": "", "text": "felt rough", "activity_id": "a2", "activity_date": "2026-09-03", "copy_of": ""}]
_map_cp = _cmap(pd.DataFrame(_cp_rows))
check("the map counts the copies (copy_of) and the passages written on a later day than their activity, each in a line of its own; a window with neither has neither line",
      "  2 passages repeat an earlier passage word for word (copy_of names it): the earlier one's words, not a second writing of them, and coded there only." in _map_cp
      and "  1 passage on an activity was written on a later day than the activity: activity_date is the activity's day, date the day of writing." in _map_cp
      and "word for word" not in _map_st and "later day" not in _map_st, _map_cp)
_cp_codes = pd.DataFrame([{"id": "C.4", "code": "fatigue", "tone": "negative", "quote": "felt rough", "status": "codebook", "coder": "m", "codebook_version": "1", "direction": "worse", "basis": "said", "about": "2026-09-03"},
                          {"id": "C.4", "code": "sleep", "tone": "negative", "quote": "rough", "status": "codebook", "coder": "m", "codebook_version": "1", "direction": "worse", "basis": "said", "about": "2026-09-04"},
                          {"id": "C.1", "code": "fatigue", "tone": "neutral", "quote": "aaa", "status": "codebook", "coder": "m", "codebook_version": "1", "direction": "worse", "basis": "said", "about": "2026-08-30"}])
check("the map's count of readings about other days than their passage's own: a passage on an earlier activity has the activity's day as its own, its readings on that day not counted (2026-10-18)",
      "; 0 readings inferred rather than said, 2 about other days than their passage's own." in _cmap(pd.DataFrame(_cp_rows), _cp_codes), _cmap(pd.DataFrame(_cp_rows), _cp_codes))
_tg = [{"id": f"C.{i}", "kind": "tag", "date": "2026-09-21", "author_role": "subject", "private": False, "lang": "", "text": t} for i, t in enumerate(["heatsession", "primary", "heatsession"], 1)]
check("the map tallies a kind whose every passage is one token with no space - a tag - most first; a kind with one longer text is not tallied (patch 0197)",
      "tag 3 (heatsession 2, primary 1)." in _cmap(pd.DataFrame(_tg)) and "tag 2." in _map_st, _cmap(pd.DataFrame(_tg)))
_codes = os.path.join(_auxdir, "context_codes_20260615_to_20261013.csv")
pd.DataFrame([{"id": "C.1", "code": "fatigue", "tone": "negative", "quote": "legs heavy", "status": "codebook", "coder": "m", "codebook_version": 1},
              {"id": "C.1", "code": "deviation", "tone": "negative", "quote": "cut it short", "status": "codebook", "coder": "m", "codebook_version": 1},
              {"id": "C.2", "code": "instruction", "tone": "neutral", "quote": "take tomorrow easy", "status": "codebook", "coder": "m", "codebook_version": 1},
              {"id": "C.3", "code": "unwell_span", "tone": "negative", "quote": "SICK", "status": "proposed", "coder": "m", "codebook_version": 1}]).to_csv(_codes, index=False)
_bd = B.BambooAI(df=pd.DataFrame({"x": [1, 2]}), df_id=None, user_id="u1", auxiliary_datasets=[_ctx, _codes])
_desc4 = _bd._dataset_description()
check("DATA with the codes file too: the codes line - counts per code, codes used, passages without a code, the proposed ones named; the codes file's head is columns and count as well",
      "codes (the model's reading, one row per code, with the words it rests on): fatigue 1, deviation 1, instruction 1, unwell_span 1 (4 of 36 codes used); 1 passage carries none; proposed: unwell_span." in _desc4
      and f"Path: {_codes}\nColumns: id, code, tone, quote, status, coder, codebook_version, direction, basis, about, day\nRows: 4" in _desc4 and "legs heavy" not in _desc4
      and "which way the codes point" not in _desc4, _desc4[-900:])
# patch 0206: a codes file written before it has no `day` - the run's first read fills it and writes the file back, so
# the kernel's CTX.codes() and a read by path have what DATA shows; a second read writes nothing
_codes_disk = pd.read_csv(_codes, dtype=str, keep_default_na=False)
_puts = []; _put0 = _bd._put_aux_file
_bd._put_aux_file = lambda p, t: _puts.append(p) or _put0(p, t)
_bd._context_cache = None
_bd._context_frames()
del _bd._put_aux_file
check("a codes file written before patch 0206 gains `day` on a run's first read - each reading's passage's own day here, none saying another - and is written back; read again, nothing is written",
      _codes_disk["day"].tolist() == ["2026-09-01", "2026-09-01", "2026-09-01", "2026-10-05"] and list(_codes_disk.columns)[-1] == "day" and _puts == [], (_codes_disk.to_dict("records"), _puts))
_empty = os.path.join(_auxdir, "context_notes_20260101_to_20260131.csv")
pd.DataFrame(columns=["id", "kind", "date", "time", "end_date", "activity_id", "event_id", "source_id", "author_id", "author_name", "author_role", "private", "lang", "text", "text_en", "chars"]).to_csv(_empty, index=False)
_desc5 = B.BambooAI(df=None, df_id=None, user_id="u1", auxiliary_datasets=[_empty])._dataset_description()
check("a context file with no rows: the map says no passages in this window", "no passages in this window: nothing was written beside the data loaded." in _desc5 and "Rows: 0" in _desc5, _desc5)
from analyst.routines import aux_kind as _ak
check("the two file kinds are known to the routines' kind table (a routine's plan binds them like the summary and wellness files)",
      _ak("datasets/u/k/context_notes_20260615_to_20261013.csv") == "context" and _ak("datasets/u/k/context_codes_20260615_to_20261013.csv") == "codes")
_rec = _bc._load_of_cached({"source": "intervals", "date_range": "2026-06-15 to 2026-10-13", "metrics": ["watts"], "key_mark": "k"}, {"aux": [_ath, _ctx, _codes]})
check("a cached frame's load record lists context and codes among its auxiliary kinds", _rec.get("aux_kinds") == ["context", "codes"] and _rec.get("start_date") == "2026-06-15", _rec)
# room for more auxiliaries (2026-10-16, patch 0181): the heads together keep to AUX_BLOCK_CHARS - every turn carries the
# block, a load brings several files and a person can attach more; past the budget a file's entry is its path and columns
# (one call for the columns of the rest), a context file's entry is exempt (it is columns and a count already)
_wide = [os.path.join(_auxdir, f"wide{k}.csv") for k in range(6)]
for _p in _wide:
    pd.DataFrame({f"column_number_{c}": [f"value_{c}_{r}" for r in range(5)] for c in range(40)}).to_csv(_p, index=False)
_descw = B.BambooAI(df=None, df_id=None, user_id="u1", auxiliary_datasets=_wide + [_ctx])._auxiliary_block()
_entries = _descw.split("AUXILIARY FILES", 1)[1].split("\n\nCONTEXT (", 1)[0].split("\n\n")
_full = [e for e in _entries if "Head:" in e]; _compact = [e for e in _entries if "(the rows are left out to keep the prompt short; read the file for them)" in e]
check("the auxiliary block keeps to its budget: six wide files and a context file - the first heads whole (cut at AUX_HEAD_CHARS each), the files past AUX_BLOCK_CHARS as path and columns, the context file's entry exempt",
      B.BambooAI.AUX_BLOCK_CHARS == 14000 and len(_full) == 4 and len(_compact) == 2 and all("Columns (40): column_number_0, column_number_1" in e and "value_" not in e for e in _compact)
      and all(f"Path: {_wide[k]}" in _compact[k - 4] for k in (4, 5)) and f"Path: {_ctx}\nColumns: id, kind, date" in _descw and "Rows: 4 (the rows are passages" in _descw
      and len(_descw) < B.BambooAI.AUX_BLOCK_CHARS + 2 * 600 + 1200, (len(_descw), [len(e) for e in _entries]))
check("the auxiliary block under the budget is as it was: every head whole", "(the rows are left out" not in B.BambooAI(df=None, df_id=None, user_id="u1", auxiliary_datasets=_wide[:3])._auxiliary_block())
# a file whose line of names passes the head's cut shows its names, all of them, not a part of that line (0434)
from unittest import mock as _mock
_wn, _wr, _ww = (os.path.join(_auxdir, n) for n in ("planned_wide.csv", "rows_cut.csv", "very_wide.csv"))
_pn = ["plot_id", "date", "regime", "soil", "field_note", "steps", "plan_doc", "availability", "tags"]
pd.DataFrame({c: (["the rain gauge was moved in June " * 60] * 5 if c in ("field_note", "steps", "plan_doc") else [f"{c}_{r}" for r in range(5)]) for c in _pn}).to_csv(_wn, index=False)
pd.DataFrame({f"yield_{c}": [f"value_{c}_{r}" for r in range(5)] for c in range(60)}).to_csv(_wr, index=False)        # its names fit, its rows do not
pd.DataFrame({f"plot_measurement_number_{c}_t_ha": ["the rain gauge was moved " * 8] * 5 for c in range(300)}).to_csv(_ww, index=False)
_hostn = B.BambooAI(df=None, df_id=None, user_id="u1", auxiliary_datasets=[_laps, _wn, _wr, _ww])
with _mock.patch.object(B.BambooAI, "_aux_columns", autospec=True, side_effect=B.BambooAI._aux_columns) as _asked:
    _en = _hostn._auxiliary_block().split("AUXILIARY FILES", 1)[1].split("\n", 1)[1].split("\n\n")
_left_out = "\n(the rows are left out to keep the prompt short; read the file for them)"
check("a file whose names pass the head's cut is shown by its names, all of them and nothing cut: the path, the count, the names, that the rows are left out - in fewer characters "
      "than a cut head takes; the names are asked for once, for the files from that one on",
      len(_en) == 4 and _en[1] == f"2.\nPath: {_wn}\nColumns (9): plot_id, date, regime, soil, field_note, steps, plan_doc, availability, tags" + _left_out
      and len(_en[1]) < 400 and _asked.call_count == 1 and _asked.call_args[0][1] == [_wn, _wr, _ww], (_en[1][:300], _asked.call_count))
check("a file as it was: one whose head is not cut, and one whose head is cut among its rows - every name in its first line, the note of the cut at its end",
      "Head:" in _en[0] and "head is cut" not in _en[0] and "Columns (" not in _en[0]
      and _en[2].split("Head:\n", 1)[1].split("\n")[0].split() == [f"yield_{c}" for c in range(60)] and _en[2].endswith("\n... [the head is cut here; read the file for the rest]")
      and "Columns (" not in _en[2] and len(_en[2]) <= B.BambooAI.AUX_HEAD_CHARS + 60, (_en[0][:80], _en[2][-90:]))
_kept = re.search(r"\[the first (\d+) are listed; read the file for the rest\]", _en[3])
check("a list of names longer than a head's room stops inside it and says how many it gave, each name whole; the count is of all the columns",
      _en[3].startswith(f"4.\nPath: {_ww}\nColumns (300): plot_measurement_number_0_t_ha, plot_measurement_number_1_t_ha, ") and _kept is not None and 50 < int(_kept.group(1)) < 300
      and f"plot_measurement_number_{int(_kept.group(1)) - 1}_t_ha, ... [the first {_kept.group(1)} are listed; read the file for the rest]" + _left_out in _en[3]
      and f"plot_measurement_number_{_kept.group(1)}_t_ha" not in _en[3] and len(_en[3]) <= B.BambooAI.AUX_HEAD_CHARS + 250
      and B.BambooAI._aux_compact(1, "x.csv", "a, bb, ccc, dddd", room=8) == "1.\nPath: x.csv\nColumns (4): a, bb, ... [the first 2 are listed; read the file for the rest]" + _left_out
      and B.BambooAI._aux_compact(1, "x.csv", "a, bb, ccc, dddd") == "1.\nPath: x.csv\nColumns (4): a, bb, ccc, dddd" + _left_out, (_en[3][:120], _en[3][-200:], len(_en[3])))
with _mock.patch.object(B.BambooAI, "_aux_columns", return_value={}):
    _unread = _hostn._auxiliary_block().split("AUXILIARY FILES", 1)[1].split("\n", 1)[1].split("\n\n")[1]
check("where the names cannot be read the entry is the cut head, as before; _names_cut says where a head's cut falls",
      _unread.startswith(f"2.\nPath: {_wn}\nHead:\n") and _unread.endswith("\n... [the head is cut here; read the file for the rest]") and "Columns" not in _unread
      and _hostn._names_cut("1.\nPath: p\nHead:\n" + "n" * 3100 + "\nrow") is True and _hostn._names_cut("1.\nPath: p\nHead:\n" + "n" * 3100) is True
      and _hostn._names_cut("1.\nPath: p\nHead:\nnames\n" + "r" * 3100) is False and _hostn._names_cut("1.\nPath: p\nError: " + "e" * 3100) is False, _unread[:120])
check("the compact entry without the columns says to read the file", B.BambooAI._aux_compact(3, "x.csv", None) == "3.\nPath: x.csv\nColumns: read the file for them\n(the rows are left out to keep the prompt short; read the file for them)")
# the rider profile (2026-10-16, docs/RIDER_PROFILE_DESIGN.md): its DATA entry is the columns, the count and a line assembled from
# the file's own rows - the measurements and each sport group's thresholds, the rest counted - never a head of five of a settings file
_rider = os.path.join(_auxdir, "rider_profile_20260615_to_20261013.csv")
pd.DataFrame([{"section": "subject", "sport_types": "", "key": "weight", "value": 71.5, "unit": "kg", "low": "", "high": "", "note": "the record's current weight"},
              {"section": "subject", "sport_types": "", "key": "age", "value": 26, "unit": "years", "low": "", "high": "", "note": ""},
              {"section": "sport", "sport_types": "Ride|VirtualRide", "key": "ftp", "value": 300, "unit": "W", "low": "", "high": "", "note": ""},
              {"section": "sport", "sport_types": "Ride|VirtualRide", "key": "lthr", "value": 170, "unit": "bpm", "low": "", "high": "", "note": ""},
              {"section": "sport", "sport_types": "Ride|VirtualRide", "key": "model_cp", "value": 295, "unit": "W", "low": "", "high": "", "note": "from the power-duration model"},
              {"section": "sport", "sport_types": "Run", "key": "threshold_pace", "value": 3.5, "unit": "m/s", "low": "", "high": "", "note": ""},
              {"section": "zone", "sport_types": "Ride|VirtualRide", "key": "hr_zone_1", "value": 140, "unit": "bpm", "low": 0, "high": 140, "note": "Z1"},
              {"section": "zone", "sport_types": "Ride|VirtualRide", "key": "hr_zone_2", "value": 155, "unit": "bpm", "low": 140, "high": 155, "note": "Z2"},
              {"section": "custom_zone", "sport_types": "Ride|VirtualRide", "key": "Breath:low", "value": "Low", "unit": "respiration", "low": 10, "high": 25, "note": "set 'Breathing'"},
              {"section": "custom_field", "sport_types": "", "key": "Lbl", "value": "INTERVAL_FIELD", "unit": "", "low": "", "high": "", "note": "select · 'Label' · options: 1 Recovery | 2 Endurance"}]).to_csv(_rider, index=False)
_descr = B.BambooAI(df=None, df_id=None, user_id="u1", auxiliary_datasets=[_ath, _rider])._dataset_description()
check("DATA with the rider profile: the entry is the path, the columns, the count with what a row is, and the Settings line from the rows - the measurements, each sport group's thresholds (the model's estimates left in the file), the rest counted; no head of rows",
      f"Path: {_rider}\nColumns: section, sport_types, key, value, unit, low, high, note\nRows: 10 (one row per setting: section, key, value, unit, the bounds for a zone, a note; read the file with pandas)\nSettings: weight 71.5 kg, age 26 years; "
      "Ride|VirtualRide: ftp 300 W, lthr 170 bpm; Run: threshold_pace 3.5 m/s; also in the file: 2 zone rows with their bounds, 1 custom zone rows in 1 set (Breath 'Breathing' on respiration), 1 custom field definitions - the codes other files' columns carry, with their options" in _descr
      and "model_cp" not in _descr and "Head:\nsection" not in _descr and "KEN" in _descr, _descr[-1100:])
from analyst import profile as _pm
check("profile_line: '' for an empty or missing frame; read_profile of a header alone is an empty frame with the columns", _pm.profile_line(None) == "" and _pm.profile_line(_pm.read_profile("")) == ""
      and list(_pm.read_profile("section,sport_types,key,value,unit,low,high,note\n").columns) == _pm.PROFILE_COLUMNS and len(_pm.read_profile("section,sport_types,key,value,unit,low,high,note\n")) == 0)
# the rule about custom sets (2026-10-16, patch 0184, Palo: a coach's own zones come from testing and are the ones meant): said
# at the end of the line when the file has custom_zone rows, and nothing of it for an account without any
_pf = _pm.read_profile(open(_rider, encoding="utf-8").read())
check("the Settings line ends with the custom-sets rule when the file has custom_zone rows - the sets are the account's own and take precedence over the standard zones, their times in the zone times file - and carries nothing of it without them",
      _pm.profile_line(_pf).endswith("; " + _pm.CUSTOM_SETS_RULE) and "take precedence over the standard zones when reading intensity" in _descr
      and "precedence" not in _pm.profile_line(_pf[_pf["section"] != "custom_zone"]) and "custom zone rows" not in _pm.profile_line(_pf[_pf["section"] != "custom_zone"]), _pm.profile_line(_pf))
# the sets named (2026-10-18): with the sets only counted, two runs of a words question guessed which set was the
# ventilatory one - each by its code, as the zone times file's set_code has it, with the stream it is cut on, in the file's
# order; the name only when it says more than the code
_sets_pf = _pm.read_profile(pd.DataFrame([{"section": "custom_zone", "sport_types": "Ride", "key": f"{c}:{z}", "value": z, "unit": u, "low": 0, "high": 1,
                                             "note": f"set '{n}' · defined as it stands on 2026-01-29 · time in it per activity is in the custom zone times file"}
                                            for c, n, u, zs in [("Powerzones", "Power zones", "watts", ["Rec", "EE"]), ("TymeWearVE", "TymeWear VE", "tidal_volume_min", ["VT1VE", "VT2VE"]),
                                                                ("TymeWearBreathingrate", "Tyme Wear - Breathing rate", "respiration", ["BRf"]), ("Lbl", "Labels for laps", "", ["x"])] for z in zs]).to_csv(index=False))
check("the Settings line names the custom sets: code, the stream it is cut on, the name only when it says more than the code (spaces, case and punctuation aside), in the file's order",
      "6 custom zone rows in 4 sets (Powerzones on watts; TymeWearVE on tidal_volume_min; TymeWearBreathingrate on respiration; Lbl 'Labels for laps'); " in _pm.profile_line(_sets_pf), _pm.profile_line(_sets_pf))
# the scales (2026-10-18): the subjective scales the account's form tracks, with the end that is good - nothing had said which,
# and a run read sleep quality the wrong way round; rendered from the rows, one shared range and note, each row whole when they differ
_sc_rows = [{"section": "subject", "sport_types": "", "key": "weight", "value": 70, "unit": "kg", "low": "", "high": "", "note": ""}] + [
    {"section": "scale", "sport_types": "", "key": k, "value": "1-4", "unit": "", "low": 1, "high": 4, "note": "N"} for k in ("soreness", "sleepQuality")]
_sc_line = _pm.profile_line(_pm.read_profile(pd.DataFrame(_sc_rows).to_csv(index=False)))
_sc_mixed = _pm.profile_line(_pm.read_profile(pd.DataFrame(_sc_rows[:2] + [dict(_sc_rows[2], value="0-10", note="M")]).to_csv(index=False)))
check("the Settings line carries the scales after the sport groups: the keys with the range and note they share, each row whole when they differ, nothing without scale rows",
      _sc_line == "weight 70 kg; soreness, sleepQuality 1-4 (N)" and _sc_mixed == "weight 70 kg; soreness 1-4 (N), sleepQuality 0-10 (M)"
      and "1-4" not in _pm.profile_line(_pm.read_profile(pd.DataFrame(_sc_rows[:1]).to_csv(index=False))), (_sc_line, _sc_mixed))
from analyst.routines import LOADER_FILES_MAX as _lfm
_tpl = open(os.path.join(ROOT, "web_app", "templates", "index.html"), encoding="utf-8").read().replace("\r\n", "\n")
_core = open(os.path.join(ROOT, "web_app", "static", "js", "core.js"), encoding="utf-8").read()
check("the auxiliary limit is one number, derived (the sixth file had tripped a literal 6): app.py takes LOADER_FILES_MAX from the loaders' registry plus room for uploads, hands it to the template, and the page sets window.MAX_AUXILIARY_DATASETS before core.js reads it",
      _lfm == 8 and "MAX_AUXILIARY_DATASETS = LOADER_FILES_MAX + UPLOAD_ROOM" in _app_src and "UPLOAD_ROOM = 4" in _app_src and "MAX_AUXILIARY_DATASETS = 6" not in _app_src
      and "common_context['max_auxiliary_datasets'] = MAX_AUXILIARY_DATASETS" in _app_src
      and 'window.MAX_AUXILIARY_DATASETS = Number("{{ max_auxiliary_datasets|default(10)|int }}") || 10;' in _tpl and _tpl.index("window.MAX_AUXILIARY_DATASETS") < _tpl.index("js/core.js")
      and "const MAX_AUXILIARY_DATASETS = Number(window.MAX_AUXILIARY_DATASETS) || 10;" in _core and "MAX_AUXILIARY_DATASETS = 6" not in _core)
# step 2 (docs/CONTEXT_DESIGN.md §5): CTX in the kernel, READ CTX through the host, [C.n] for the report guard and the page
_pre = _bd._kernel_prelude()
check("the kernel prelude defines CTX over the loaded context and codes files (no documents on this thread: the prelude is the context's alone); none without a context file",
      _pre == _bd._context_prelude() and "CTX = _BambooContext(" in _pre and repr(_ctx) in _pre and repr(_codes) in _pre and _bb._kernel_prelude() == "" and _bb._context_prelude() == "", _pre[-300:])
_ns = {}
exec(_pre, _ns)
_CTX = _ns["CTX"]
check("CTX in a kernel: frame() (no day of its own: `day` is the codes', the day a reading describes - patch 0206), codes() with `day`, grep by pattern/kind/author, around a day, between two days, on an activity, text(ref) - printed as text, not frames, unless asked",
      len(_CTX.frame()) == 4 and "day" not in _CTX.frame().columns and len(_CTX.codes()) == 4 and _CTX.codes()["day"].dt.strftime("%Y-%m-%d").tolist() == ["2026-09-01", "2026-09-01", "2026-09-01", "2026-10-05"] and "C.1" in _CTX.grep("legs") and "C.2" not in _CTX.grep("legs") and "C.2" in _CTX.grep("easy", author="coach")
      and "C.1" in _CTX.around("2026-09-02", days=1) and "C.3" not in _CTX.around("2026-09-02", days=1) and "C.3" in _CTX.between("2026-10-01", "2026-10-31") and "C.4" in _CTX.between("2026-10-01", "2026-10-31")
      and "C.1" in _CTX.on("a1") and "C.2" in _CTX.on("a1") and "C.3" not in _CTX.on("a1") and "legs heavy today, cut it short" in _CTX.text("C.1") and "4 passages" in repr(_CTX)
      and _CTX.grep("legs", as_frame=True).shape[0] == 1, (_CTX.grep("legs"), repr(_CTX)))
check("CTX.frame()'s private is true or false, not the file's text (2026-10-18: a run summed the text column and lost a turn)",
      _CTX.frame()["private"].tolist() == [False, False, False, True] and _CTX.frame()["private"].dtype == bool, _CTX.frame()["private"].tolist())
# 2026-10-19: the two tables come typed, as pandas reads any file - a run had lost six turns to dates read as text (a
# comparison with a Timestamp failed) and blanks that were "" rather than missing (copy_of.isna() kept nothing)
_fr, _cd = _CTX.frame(), _CTX.codes()
_ws, _rd_ = pd.Timestamp("2026-09-01"), pd.Timestamp("2026-10-06")
check("CTX.frame() typed: date, end_date and activity_date are datetimes (NaT where blank), a blank in any other column is missing (copy_of.isna() is true of every passage that is no copy, activity_id of one on no activity), "
      "chars a number, the text columns text with '' where there is nothing; a window taken by comparing date with Timestamps; the English rendering kept beside the original",
      str(_fr["date"].dtype).startswith("datetime64") and str(_fr["end_date"].dtype).startswith("datetime64") and str(_fr["activity_date"].dtype).startswith("datetime64")
      and _fr["end_date"].isna().tolist() == [True, True, False, True] and _fr["copy_of"].isna().all() and _fr["activity_id"].isna().tolist() == [False, False, True, True]
      and _fr["chars"].tolist() == [30, 18, 10, 16] and (_fr["text_en"] == "").all() and _fr["text"].tolist()[0] == "legs heavy today, cut it short"
      and len(_fr[(_fr["date"] >= _ws) & (_fr["date"] <= _rd_)]) == 3 and _fr[_fr["copy_of"].isna()].shape[0] == 4, _fr.dtypes.to_dict())
check("CTX.codes() typed: day a datetime, about missing where the reading is the passage's own, quote text; a window by day; the columns an older file lacks are there, missing",
      str(_cd["day"].dtype).startswith("datetime64") and _cd["about"].isna().all() and _cd["direction"].isna().all() and (_cd["quote"] != "").all()
      and len(_cd[(_cd["day"] >= _ws) & (_cd["day"] <= _rd_)]) == 4 and list(_cd.columns) == ["id", "code", "tone", "quote", "status", "coder", "codebook_version", "direction", "basis", "about", "day"], _cd.dtypes.to_dict())
check("the printing calls read the passages as written and are unchanged; rows asked for with as_frame=True are the typed frame's; repr says the span as written",
      _CTX.grep("legs") == "[C.1] 2026-09-01 · activity_message · subject: legs heavy today, cut it short" and str(_CTX.grep("legs", as_frame=True)["date"].dtype).startswith("datetime64")
      and _CTX.around("2026-09-02", days=1, as_frame=True)["id"].tolist() == ["C.1", "C.2"] and _CTX.on("a1", as_frame=True)["copy_of"].isna().all()
      and repr(_CTX) == "CTX: 4 passages from 2026-09-01 to 2026-10-09, codes in CTX.codes()", (_CTX.grep("legs"), repr(_CTX)))
# the activity's day where a passage is written later than its activity (patch 0196): in CTX's printed lines and in where_of (the Reader's and the chips' place)
_ns_a = {}
_ctx_a = os.path.join(_auxdir, "context_notes_20260901_to_20260930.csv")
pd.DataFrame([{"id": "C.1", "kind": "activity_message", "date": "2026-09-02", "time": "01:30", "activity_id": "a1", "activity_date": "2026-09-01", "author_role": "subject", "private": "False", "lang": "", "text": "felt rough today", "text_en": ""},
              {"id": "C.2", "kind": "activity_message", "date": "2026-09-01", "time": "18:00", "activity_id": "a1", "activity_date": "2026-09-01", "author_role": "coach", "private": "False", "lang": "", "text": "easy tomorrow", "text_en": ""}]).to_csv(_ctx_a, index=False)
exec(__import__("analyst.context", fromlist=["kernel_api_source"]).kernel_api_source(_ctx_a), _ns_a)
from analyst.context import where_of as _where_of
check("a passage written on a later day than its activity says the activity's day where it is printed (CTX's lines, where_of); one written that day does not",
      "[C.1] 2026-09-02 · activity_message · subject · the activity of 2026-09-01: felt rough today" in _ns_a["CTX"].on("a1") and "[C.2] 2026-09-01 · activity_message · coach: easy tomorrow" in _ns_a["CTX"].on("a1")
      and _where_of({"date": "2026-09-02", "kind": "activity_message", "author_role": "subject", "activity_date": "2026-09-01"}) == "2026-09-02 · activity_message · subject · the activity of 2026-09-01"
      and _where_of({"date": "2026-09-01", "kind": "activity_message", "author_role": "coach", "activity_date": "2026-09-01"}) == "2026-09-01 · activity_message · coach", _ns_a["CTX"].on("a1"))
# patch 0206 (2026-10-18): the day each reading describes, in the codes table the analyst reads - CTX.days() and
# CTX.episodes() (0204) were never called in three runs; both models matched the words to the numbers by their own
# reckoning of a passage's day
_dn = [{"id": "C.1", "kind": "activity_message", "date": "2026-09-01", "activity_id": "a1", "activity_date": "2026-09-01", "author_role": "subject", "text": "legs heavy"},
       {"id": "C.2", "kind": "activity_message", "date": "2026-09-03", "activity_id": "a2", "activity_date": "2026-09-02", "author_role": "subject", "text": "heavy again"},
       {"id": "C.3", "kind": "day_note", "date": "2026-09-05", "activity_id": "", "activity_date": "", "author_role": "subject", "text": "still heavy"},
       {"id": "C.5", "kind": "day_note", "date": "2026-09-10", "activity_id": "", "activity_date": "", "author_role": "subject", "text": "unwell since the 8th, better tomorrow"}]
_dc = [("C.1", "fatigue", ""), ("C.2", "fatigue", ""), ("C.3", "fatigue", "2026-09-04"), ("C.5", "illness", "2026-09-08..2026-09-10"),
       ("C.5", "illness", "next week"), ("C.9", "fatigue", "")]
_ctx_d, _codes_d = os.path.join(_auxdir, "context_notes_20260901_to_20260921.csv"), os.path.join(_auxdir, "context_codes_20260901_to_20260921.csv")
pd.DataFrame(_dn).to_csv(_ctx_d, index=False)
_codes_df = pd.DataFrame([dict(id=i, code=c, tone="", quote="", status="codebook", coder="m", codebook_version="1", direction="worse", basis="said", about=a) for i, c, a in _dc])
from analyst.context import reading_days as _rdays
_rd = _rdays(_codes_df, pd.DataFrame(_dn))
check("reading_days: the day each reading describes - its about, the first day of a range, else its passage's own (the activity's, for one written later); a value that is not a day takes the passage's own; a passage the context lacks has none",
      _rd == ["2026-09-01", "2026-09-02", "2026-09-04", "2026-09-08", "2026-09-10", ""] and _rdays(_codes_df.iloc[:0], pd.DataFrame(_dn)) == []
      and _rdays(_codes_df.drop(columns=["about"]), pd.DataFrame(_dn))[:3] == ["2026-09-01", "2026-09-02", "2026-09-05"], _rd)
_codes_df.assign(day=_rd).to_csv(_codes_d, index=False)
_ns_d = {}
exec(__import__("analyst.context", fromlist=["kernel_api_source"]).kernel_api_source(_ctx_d, _codes_d), _ns_d)
check("CTX.codes() carries the file's `day` (a datetime, NaT where the file has none); CTX has no tables by day (CTX.days() and CTX.episodes() are gone) and the kernel source defines nothing beside CTX's class; an empty codes table has the column too",
      [("" if pd.isna(x) else x.strftime("%Y-%m-%d")) for x in _ns_d["CTX"].codes()["day"]] == _rd and not hasattr(_ns_d["CTX"], "days") and not hasattr(_ns_d["CTX"], "episodes")
      and "_bamboo_ctx_days" not in _ns_d and "_bamboo_ctx_episodes" not in _ns_d
      and "day" in _ns_d["_BambooContext"](_ctx_d, "").codes().columns and len(_ns_d["_BambooContext"](_ctx_d, "").codes()) == 0, _ns_d["CTX"].codes().to_dict("records"))
_map_d = _cmap(pd.DataFrame(_dn).assign(private=False, lang=""), pd.read_csv(_codes_d, dtype=str, keep_default_na=False))
check("the map: the directions' line as before, no line of stretches", "which way the codes point for the person (worse/better/neutral): fatigue 4/0/0, illness 2/0/0;" in _map_d and "stretches" not in _map_d, _map_d)
check("unit_text resolves a context passage for the report guard - the English rendering when there is one - and says None for an id the context does not hold",
      _bc._unit_text("C.1") == "legs heavy today, cut it short" and _bc._unit_text("C.9") is None and _bb._unit_text("C.1") is None)
_bc.models.llm_call = lambda *a, **k: '- [C.1] "legs heavy today"\n- [C.2] "take tomorrow easy"\n- [C.1] "legs light"\nSUMMARY: Heavy legs, an easy day asked [C.1][C.2].'
_dg, _read_used = _bc._read("CTX how were the legs")
check("READ CTX dispatches to the context: the Reader's quotes verified against the passages, the digest under [C.n] with day, kind and author, the unverifiable quote dropped",
      _dg.startswith("PASSAGES") and '- [C.1] (2026-09-01 · activity_message · subject) "legs heavy today"' in _dg and '- [C.2] (2026-09-01 · activity_message · coach Coach) "take tomorrow easy"' in _dg
      and "legs light" not in _dg and _bc._last_read_query == "CTX how were the legs" and [x["id"] for x in _bc._last_read_passages] == ["C.1", "C.2"]
      and set(_read_used) == {"cost"}, (_dg, _read_used))
check("READ CTX without a question is answered without a reader call", _bc._read("CTX")[0].startswith("(READ CTX needs what you are looking for") and _bc._last_read_passages == [])
_bc.models.llm_call = lambda *a, **k: "NO"
check("a documents' READ still goes to the documents (none on this thread: the message says so)", _bc._read("D1 the sample")[0].startswith("(no documents are attached"), _bc._read("D1 the sample"))
# the pane event after a READ over a rendered passage carries the original beside the quote (S2: the chip's hover)
_ctx_da = os.path.join(_auxdir, "context_notes_20260101_to_20260430.csv")
pd.DataFrame([{"id": "C.1", "kind": "activity_message", "date": "2026-03-01", "time": "08:10", "end_date": "", "activity_id": "a1", "event_id": "", "source_id": "1", "author_id": "i1", "author_name": "", "author_role": "subject", "private": False, "lang": "da", "text": "benene var tunge", "text_en": "the legs were heavy", "chars": 16}]).to_csv(_ctx_da, index=False)
_be = B.BambooAI(df=None, df_id=None, user_id="u1", auxiliary_datasets=[_ctx_da])
_be.models.llm_call = lambda *a, **k: '- [C.1] "the legs were heavy"\nSUMMARY: heavy [C.1].'
_dg2, _ = _be._read("CTX the legs")
import queue as _q2
_be.output_manager.output_queue = _q2.Queue()
from analyst import Notebook as _NB2, Run as _Run2
_nb2 = _NB2("t-ctx"); _run2 = _nb2.new_run("q"); _be.notebook = _nb2
_be._emit({"type": "read", "run": _run2.id, "text": _dg2, "query": "CTX the legs"})
_pev = [json.loads(_be.output_manager.output_queue.get()) for _ in range(_be.output_manager.output_queue.qsize())]
_plk = next(e for e in _pev if e.get("type") == "pane_lookup")
check("the pane's READ row carries the passage with its place marked 'rendered from da', the English quote and the original - the chip shows both",
      _plk["passages"] == [{"id": "C.1", "where": "2026-03-01 · activity_message · subject (rendered from da)", "quote": "the legs were heavy", "original": "benene var tunge"}] and _plk["query"] == "CTX the legs", _plk)
check("the report guard reads the rendering: unit_text of a rendered passage is its English text", _be._unit_text("C.1") == "the legs were heavy")
# the passages a report cites - bracketed or by bare id - resolved for the chips' hover at report time (2026-10-14)
_cp = _be._cited_passages("**C.1 - written 2026-03-01** [cell 1] and [C.1] again; C.7 is not there, nor D1.3; `CTX.text('C.1')` is code")
check("_cited_passages: one entry per cited passage, bracketed or bare, with its place, the rendering as the quote and the original; ids that do not resolve are left out",
      _cp == [{"id": "C.1", "where": "2026-03-01 · activity_message · subject (rendered from da)", "quote": "the legs were heavy", "original": "benene var tunge"}], _cp)
_be.output_manager.output_queue = _q2.Queue()
_be._emit({"type": "report", "run": _run2.id, "text": "The legs: C.1 says so [cell 1]."})
_be._emit({"type": "report", "run": _run2.id, "text": "Nothing cited [cell 1]."})
_pev2 = [json.loads(_be.output_manager.output_queue.get()) for _ in range(_be.output_manager.output_queue.qsize())]
check("the report event sends the cited passages to the page as pane_passages, before the answer renders; a report citing none sends nothing",
      [e.get("type") for e in _pev2] == ["pane_passages"] and _pev2[0]["passages"][0]["id"] == "C.1" and _pev2[0]["passages"][0]["original"] == "benene var tunge", _pev2)
# the frames are read once per load: a load assigns the auxiliary list, which drops them (step 3 re-uploads the context file under its name)
_n0 = len(_be._context_frames()[0])
pd.DataFrame([{"id": "C.1", "kind": "day_note", "date": "2026-03-02", "time": "", "end_date": "", "activity_id": "", "event_id": "", "source_id": "1", "author_id": "i1", "author_name": "", "author_role": "subject", "private": False, "lang": "", "text": "fine", "text_en": "", "chars": 4},
              {"id": "C.2", "kind": "day_note", "date": "2026-03-03", "time": "", "end_date": "", "activity_id": "", "event_id": "", "source_id": "2", "author_id": "i1", "author_name": "", "author_role": "subject", "private": False, "lang": "", "text": "tired " * 80, "text_en": "", "chars": 480}]).to_csv(_ctx_da, index=False)
_n1 = len(_be._context_frames()[0])
_be.auxiliary_datasets = [_ctx_da]
_n2 = len(_be._context_frames()[0])
check("the context frames are cached until the auxiliary list is assigned again (a load): the file rewritten under its name is read then, not before", (_n0, _n1, _n2) == (1, 1, 2) and (_be._unit_text("C.2") or "").strip() == ("tired " * 80).strip(), (_n0, _n1, _be._unit_text("C.2")))
_cp2 = _be._cited_passages("C.2 goes on")
check("a long passage is clipped for the hover - 300 characters and an ellipsis - and an English passage carries no original", 295 <= len(_cp2[0]["quote"]) <= 301 and _cp2[0]["quote"].endswith("\u2026") and _cp2[0]["quote"].startswith("tired tired") and "original" not in _cp2[0] and _cp2[0]["where"] == "2026-03-03 · day_note · subject", _cp2)
# ---- step 3: the coding pass at load (bambooai/context_host.py) on a local instance with a scripted Coder ----
from analyst import coder as _coder, codebook as _cb
from analyst.coded import CodedStore as _CS
_ctxdir = tempfile.mkdtemp(); _ctx3 = os.path.join(_ctxdir, "context_notes_20260801_to_20260831.csv")
_rows3 = [{"id": f"C.{i}", "kind": k, "date": d, "time": "", "end_date": "", "activity_id": "", "event_id": "", "source_id": str(100 + i), "author_id": a, "author_name": n, "author_role": r, "private": False, "lang": "", "text": t, "text_en": "", "chars": len(t)}
          for i, (k, d, a, n, r, t) in enumerate([("day_note", "2026-08-02", "i1", "", "subject", "slept badly, legs flat all day"),
                                                 ("activity_message", "2026-08-03", "i1", "", "subject", "Benene var tunge fra den første stigning, men det gik."),
                                                 ("activity_message", "2026-08-03", "c1", "Kim", "coach", "Keep the next two days easy."),
                                                 ("tag", "2026-08-05", "i1", "", "subject", "sick"),
                                                 ("plan_note", "2026-08-06", "c1", "Kim", "coach", "Long climbs at a steady effort; stop if the legs go flat.")], 1)]
pd.DataFrame(_rows3).to_csv(_ctx3, index=False)
_calls3 = []; _fails3 = [0]
_lock3 = __import__("threading").Lock()
def _coder_reply(*a, **k):
    msgs = a[1] if len(a) > 1 else k.get("messages")
    user = msgs[-1]["content"]
    ids = re.findall(r"^\[(C\.\d+)\] ", user, re.M)
    with _lock3:
        _calls3.append((k.get("agent"), k.get("chain_id"), msgs[0]["content"][:20], ids, user))
        if "C.5" in ids and _fails3[0] < 2:
            _fails3[0] += 1
            return "not json at all"                   # the batch with C.5 fails in both rounds: its passage stays uncoded and the report counts it
    out = {"C.1": {"id": "C.1", "codes": [{"code": "sleep", "quote": "slept badly", "direction": "worse", "basis": "said", "about": "2026-08-01..2026-08-02"},
                                         {"code": "fatigue", "quote": "legs flat all day", "direction": "worse", "basis": "said", "about": ""}], "tone": "negative", "lang": "en"},
           "C.2": {"id": "C.2", "codes": ["fatigue", "heavy legs"], "tone": "mixed", "quotes": {"fatigue": "Benene var tunge", "heavy legs": "tunge"}, "lang": "da", "text_en": "The legs were heavy from the first climb, but it went.", "propose": [{"code": "heavy legs", "definition": "the legs feel heavy"}]},
           "C.3": {"id": "C.3", "codes": ["instruction", "nonsense"], "tone": "neutral", "quotes": {"instruction": "Keep the next two days easy", "nonsense": "Keep"}, "lang": "en"},
           "C.4": {"id": "C.4", "codes": ["illness"], "tone": "negative", "quotes": {"illness": "sick"}, "lang": "en"},
           "C.5": {"id": "C.5", "codes": ["instruction"], "tone": "neutral", "quotes": {"instruction": "stop if the legs go flat"}, "lang": "en"}}
    return "\n".join(json.dumps(out[i]) for i in ids if i in out)
_saved_n = _coder.BATCH_PASSAGES; _coder.BATCH_PASSAGES = 3
try:
    _bf = B.BambooAI(df=None, df_id=None, user_id="u3", auxiliary_datasets=[_ctx3])
    _bf.models.llm_call = _coder_reply
    _prog = []
    _rep = _bf.code_context(_ctx3, progress=lambda k, n: _prog.append((k, n)), billing_chain_id="load-1", key_mark="k-one")
finally:
    _coder.BATCH_PASSAGES = _saved_n
_notes3 = pd.read_csv(_ctx3, dtype=str, keep_default_na=False)
_codes3_path = _ctx3.replace("context_notes_", "context_codes_")
_codes3 = pd.read_csv(_codes3_path, dtype=str, keep_default_na=False) if os.path.exists(_codes3_path) else None
check("the pass: the tag set aside as a label (patch 0197), a batch of three and one in parallel, then a second round for the passage no reply answered (that batch failing both times); the report counts the passages, the coded, the uncoded, the rendered, the proposal, the failed batches, the unanswered and the labels; the calls on the Coder seat (absent in this config: the Reader's, so the analyst's) under the billing chain",
      sorted(_prog) == [(1, 2), (2, 2), (3, 3)] and _rep["passages"] == 5 and _rep["coded"] == 3 and _rep["uncoded"] == 2 and _rep["rendered"] == 1 and _rep["proposed"] == 1 and _rep["proposals"] == ["heavy_legs"]
      and _rep["failed_batches"] == 2 and _rep["unanswered"] == 1 and _rep["batches"] == 3 and _rep["reused"] == 0 and _rep["dropped"] == {"unknown_code": 1} and _rep["codes_path"] == _codes3_path and _rep["codebook_version"] == 1
      and _rep["labels"] == 1 and _rep["copies"] == 0
      and len(_calls3) == 3 and all(c[0] == "Investigator" and c[1] == "load-1" and c[2].startswith("You are the Coder") for c in _calls3) and sorted(len(c[3]) for c in _calls3) == [1, 1, 3]
      and not any("C.4" in c[3] for c in _calls3), (_rep, _prog, [(c[0], c[1], c[2], c[3]) for c in _calls3]))
check("the context file rewritten in place with the language and the renderings - the Danish passage rendered, the English ones lang en and empty, the unanswered one untouched - every other column as it was "
      "(a file from an older executor gains the two later columns, empty: activity_date and copy_of)",
      list(_notes3.columns) == list(pd.DataFrame(_rows3).columns) + ["activity_date", "copy_of"] and _notes3.set_index("id").loc["C.2", ["lang", "text_en"]].tolist() == ["da", "The legs were heavy from the first climb, but it went."]
      and _notes3.set_index("id").loc["C.1", ["lang", "text_en"]].tolist() == ["en", ""] and _notes3.set_index("id").loc["C.5", ["lang", "text_en"]].tolist() == ["", ""] and _notes3.set_index("id").loc["C.2", "text"].startswith("Benene")
      and _notes3.set_index("id").loc["C.4", ["lang", "text_en"]].tolist() == ["", ""], _notes3[["id", "lang", "text_en"]].to_dict("records"))
check("the codes file beside it: the design's columns, the rows that passed the checks (the unknown code dropped), the proposal's row marked, the coder and the version on every row; "
      "a code read in the format of patch 0198 carries its direction, basis and days, one read in the older format none; every row its `day` (patch 0206) - a range's first day, else the passage's own",
      _codes3 is not None and list(_codes3.columns) == ["id", "code", "tone", "quote", "status", "coder", "codebook_version", "direction", "basis", "about", "day"]
      and _codes3["day"].tolist() == ["2026-08-01", "2026-08-02", "2026-08-03", "2026-08-03", "2026-08-03"]
      and _codes3.iloc[0][["direction", "basis", "about"]].tolist() == ["worse", "said", "2026-08-01..2026-08-02"] and _codes3.iloc[2][["direction", "basis", "about"]].tolist() == ["", "", ""]
      and [(r["id"], r["code"], r["status"]) for r in _codes3.to_dict("records")] == [("C.1", "sleep", "codebook"), ("C.1", "fatigue", "codebook"), ("C.2", "fatigue", "codebook"), ("C.2", "heavy_legs", "proposed"), ("C.3", "instruction", "codebook")]
      and (_codes3["coder"] == "fake/model").all() and (_codes3["codebook_version"] == "1").all() and _codes3.iloc[2]["quote"] == "Benene var tunge", None if _codes3 is None else _codes3.to_dict("records"))
_book3 = _cb.load(_bf._user_storage())
check("the user's codebook under storage/<user>/context: seeded by the pass, the proposal stored as proposed with the coder as its proposer and an example, the load's uses recorded",
      os.path.exists(os.path.join(os.getcwd(), "storage", "u3", "context", "codebook.json")) and len(_book3["codes"]) == 37 and next(c for c in _book3["codes"] if c["code"] == "heavy_legs")["status"] == "proposed"
      and next(c for c in _book3["codes"] if c["code"] == "heavy_legs")["proposed_by"] == "fake/model" and next(c for c in _book3["codes"] if c["code"] == "fatigue")["uses"] == 2, [(c["code"], c.get("uses")) for c in _book3["codes"] if c.get("uses")])
# the store (D1's fallback): the passages this pass answered are remembered per subject; a second load of the same words codes nothing
_retry = [c for c in _calls3 if c[3] == ["C.5"]]
check("each batch carries the passages before it for reference (patch 0198): the second round's lone passage comes with the three read before it - the tag left out - each on a line of its own",
      _retry and all("EARLIER PASSAGES (3; for reference, not to code):\nC.1 · 2026-08-02 · day_note · subject: slept badly, legs flat all day\nC.2 · " in c[4]
                     and "\nC.3 · 2026-08-03 · activity_message · coach Kim: Keep the next two days easy.\n\nPASSAGES (1;" in c[4] and "C.4 ·" not in c[4] for c in _retry)
      and all("EARLIER PASSAGES" not in c[4] for c in _calls3 if "C.1" in c[3]), [c[4][:400] for c in _retry])
_store3 = _CS(_bf._user_storage(), "k-one").load()
check("the coded passages are remembered under storage/<user>/context/<key mark>/coded.json - the three answered ones with their rendering and codes, the unanswered one not, the tag never sent",
      os.path.exists(_store3.path) and len(_store3.entries) == 3 and _store3.entries["activity_message:102"]["text_en"].startswith("The legs were heavy") and [c["code"] for c in _store3.entries["activity_message:102"]["codes"]] == ["fatigue", "heavy_legs"]
      and "plan_note:105" not in _store3.entries and "tag:104" not in _store3.entries
      and all(e.get("reading") == 4 for e in _store3.entries.values()) and _store3.entries["day_note:101"]["codes"][0]["about"] == "2026-08-01..2026-08-02", (_store3.path, sorted(_store3.entries)))
pd.DataFrame(_rows3).to_csv(_ctx3, index=False)          # the window loaded again: the same words, the file fresh from the executor
_bf.auxiliary_datasets = [_ctx3]
_n_before = len(_calls3); _fails3[0] = 2                 # C.5's batch would answer now
_rep2 = _bf.code_context(_ctx3, billing_chain_id="load-2", key_mark="k-one")
_codes3b = pd.read_csv(_codes3_path, dtype=str, keep_default_na=False)
check("the second load reuses the three coded passages without a call and codes only the one the store lacks; the files are written as before, the reused rows keeping their coder and version",
      _rep2["reused"] == 3 and _rep2["coded"] == 4 and len(_calls3) == _n_before + 1 and _calls3[-1][3] == ["C.5"] and _rep2["unanswered"] == 0
      and [(r["id"], r["code"]) for r in _codes3b.to_dict("records")][-1] == ("C.5", "instruction") and len(_codes3b) == 6 and _rep2["batches"] == 1, (_rep2, _calls3[-1][3]))
_rows3b = [dict(r, text=(r["text"] + " Edited.") if r["id"] == "C.1" else r["text"]) for r in _rows3]
pd.DataFrame(_rows3b).to_csv(_ctx3, index=False)
_bf.auxiliary_datasets = [_ctx3]
_rep3 = _bf.code_context(_ctx3, billing_chain_id="load-3", key_mark="k-one")
check("a passage whose text changed is coded again (its key is the kind and the source id, its text hash the guard)", _rep3["reused"] == 3 and _calls3[-1][3] == ["C.1"], (_rep3["reused"], _calls3[-1][3]))
# a copy (copy_of, the executor's mark) is not sent to the coder: it takes the rendering of the passage it repeats (patch 0197)
_ctx5 = os.path.join(_ctxdir, "context_notes_20260701_to_20260731.csv")
_long = "Pust ind i fire sekunder, hold vejret i syv, pust ud i otte; seks runder med hvile imellem dem alle sammen."
pd.DataFrame([dict(_rows3[0], id="C.1", kind="plan_note", text=_long, chars=len(_long), source_id="501"),
              dict(_rows3[1], id="C.2", kind="activity_note", text=_long, chars=len(_long), source_id="502", copy_of="C.1")]).to_csv(_ctx5, index=False)
_calls5 = []
def _coder5(*a, **k):
    ids = re.findall(r"^\[(C\.\d+)\] ", a[1][-1]["content"], re.M); _calls5.append(ids)
    return "\n".join(json.dumps({"id": i, "codes": ["recovery"], "tone": "neutral", "quotes": {"recovery": "seks runder"}, "lang": "da", "text_en": "Breathe in for four seconds, hold for seven, out for eight; six rounds with rest between them all."}) for i in ids)
_b5 = B.BambooAI(df=None, df_id=None, user_id="u5", auxiliary_datasets=[_ctx5])
_b5.models.llm_call = _coder5
_rep5 = _b5.code_context(_ctx5)
_n5 = pd.read_csv(_ctx5, dtype=str, keep_default_na=False).set_index("id")
_c5 = pd.read_csv(_ctx5.replace("context_notes_", "context_codes_"), dtype=str, keep_default_na=False)
check("a copy is not sent to the coder and carries no codes of its own; it takes the rendering of the passage it repeats; the report counts it",
      _calls5 == [["C.1"]] and _c5["id"].tolist() == ["C.1"] and _n5.loc["C.2", "text_en"] == _n5.loc["C.1", "text_en"] != "" and _n5.loc["C.2", "lang"] == "da"
      and _rep5["copies"] == 1 and _rep5["coded"] == 1 and _rep5["unanswered"] == 0, (_calls5, _c5.to_dict("records"), _rep5))
_bf.auxiliary_datasets = [_ctx3, _codes3_path]            # as the load route does once the pass ends
_map3 = _bf._context_map()
check("DATA after the pass: the map's languages and codes line - counts per code, 'of 36 codes used', the uncoded, the proposal; unit_text and the chips read the rendering, the original beside it",
      "languages en 3, da 1" in _map3 and "codes (the model's reading, one row per code, with the words it rests on): fatigue 2, instruction 2, sleep 1, heavy_legs 1 (4 of 36 codes used); 0 passages carry none; proposed: heavy_legs." in _map3
      and "  which way the codes point for the person (worse/better/neutral): sleep 1/0/0, fatigue 1/0/0; 0 readings inferred rather than said, 1 about other days than their passage's own." in _map3
      and _bf._unit_text("C.2") == "The legs were heavy from the first climb, but it went." and _bf._cited_passages("[C.2]")[0]["original"].startswith("Benene") and "(rendered from da)" in _bf._cited_passages("[C.2]")[0]["where"], _map3)
_bf._context_coding = {"status": "running"}
check("while the pass runs behind a load the map says so", "the coding pass is still running behind the load" in _bf._context_map())
_bf._context_coding = None
check("the Coder seat: 'Coder' when the config carries it, the Reader's seat otherwise (the analyst's here)",
      _bf._coder_seat() == "Investigator" and (lambda cfg: (setattr(_bf.models, "config", {"agent_configs": cfg + [{"agent": "Coder", "details": {"model": "m", "provider": "fake"}}]}), _bf._coder_seat())[1])(list(_bf.models.config["agent_configs"])) == "Coder")
_bg = B.BambooAI(df=None, df_id=None, user_id="u3", auxiliary_datasets=[_empty])
_rep_e = _bg.code_context(_empty)
check("a context file with no passages: nothing to code, no call, no codes file; a file that cannot be read: an error in the report and nothing written",
      _rep_e["passages"] == 0 and _rep_e["coded"] == 0 and not os.path.exists(_empty.replace("context_notes_", "context_codes_")) and _bg.code_context(os.path.join(_ctxdir, "context_notes_19990101_to_19990131.csv")).get("error") == "the context file could not be read", _rep_e)
# the load route (web_app/integrations/intervals.py _coding_start): the load completes at once; the pass runs in a thread
# behind it; /intervals/context_coding/<job_id> says where it is; the codes file joins the session's files when it ends
import time as _time, threading as _thr
if not hasattr(sys.modules.get("flask"), "Flask"):
    sys.modules.pop("flask", None)
for _n in ("store_intervals_api_key", "remove_intervals_api_key", "get_intervals_integration_status", "get_user_subscription"):
    setattr(_fs, _n, lambda *a, **k: {"ok": True, "data": {}})
sys.modules["auth"] = _fa; sys.modules["auth.supabase_client"] = _fs
sys.modules.pop("integrations.intervals", None)
import integrations.intervals as IV
_ctx4 = os.path.join(_ctxdir, "context_notes_20260901_to_20260930.csv")
pd.DataFrame(_rows3[:4]).to_csv(_ctx4, index=False)
_bh = B.BambooAI(df=None, df_id=None, user_id="u3", auxiliary_datasets=[_ctx4])
_gate = _thr.Event(); _calls4 = []
def _slow_coder(*a, **k):
    _calls4.append(1); _gate.wait(5)
    msgs = a[1]; found = re.findall(r"^\[(C\.\d+)\] [^\n]*\n([^\n]+)", msgs[-1]["content"], re.M)
    return "\n".join(json.dumps({"id": i, "codes": ["fatigue"], "tone": "negative", "quotes": {"fatigue": t[:5]}, "lang": "en"}) for i, t in found if i != "C.2")
_bh.models.llm_call = _slow_coder
_charged = []
_bh.log_and_call_manager.charge_for_completed_query = lambda cid: _charged.append(cid)
IV.intervals_bp.get_bamboo_ai = lambda sid: _bh; IV.intervals_bp.bamboo_ai_instances = {}; IV.intervals_bp.logger = logging.getLogger("t")
_prefs4 = {"auxiliary_datasets": [_ath, _ctx4], "load": {"key": "k-four"}}
_res4 = {"aux_datasets": [_ath, _ctx4], "context": {"passages": 4, "kinds": {"day_note": 1}, "subject_id": "i77001"}}
_res_plain = {"aux_datasets": [_ath]}
IV._coding_start("job-0", "s1", _res_plain, {"auxiliary_datasets": [_ath]})
check("a completed load without a context file starts nothing", _res_plain == {"aux_datasets": [_ath]} and "job-0" not in IV._coding_states())
IV._coding_start("job-4", "s1", _res4, _prefs4)
_t0 = _time.time()
while not _calls4 and _time.time() - _t0 < 5: _time.sleep(0.02)
_view1 = IV._coding_view(IV._coding_states()["job-4"])
check("the first completion starts the pass in a thread and completes the load at once: the result says the pass is running; the status view carries the coder's progress; the instance knows a pass is running",
      _res4["context"]["coding"]["status"] == "running" and _view1["status"] == "running" and _view1["message"] == "Coding the context…" and len(_calls4) == 1 and (_bh._context_coding or {}).get("status") == "running", (_res4["context"], _view1))
_res4b = {"aux_datasets": [_ath, _ctx4], "context": {"passages": 4}}
IV._coding_start("job-4", "s1", _res4b, _prefs4)
check("a completion read again while the pass runs: the same pass, no second thread", _res4b["context"]["coding"]["status"] == "running" and len(_calls4) == 1)
_gate.set()
_t0 = _time.time()
while IV._coding_states()["job-4"]["status"] == "running" and _time.time() - _t0 < 10: _time.sleep(0.02)
_view2 = IV._coding_view(IV._coding_states()["job-4"])
_codes4 = _ctx4.replace("context_notes_", "context_codes_")
check("when the pass ends: the status view is done with the codes file and the line, the codes file has joined the session's auxiliary files and the instance's (assigned, so its frames are read again), the billing chain charged once",
      _view2["status"] == "done" and _view2["codes_path"] == _codes4 and _view2["line"] == "2 of 4 coded, 1 tag left as a label, 1 not read by the coder, 1 batch failed" and _view2["percent"] == 100
      and _prefs4["auxiliary_datasets"] == [_ath, _ctx4, _codes4] and _bh.auxiliary_datasets == [_ath, _ctx4, _codes4] and len(_charged) == 1 and os.path.exists(_codes4) and len(_calls4) == 2, (_view2, _prefs4, _charged, len(_calls4)))
check("the store of coded passages is the subject's: under storage/<user>/context/<athlete id>/ as the job's report names the athlete, not under the key's mark (2026-10-14: a coach switches athletes; a regenerated key keeps the store)",
      os.path.exists(os.path.join(os.getcwd(), "storage", "u3", "context", "i77001", "coded.json")) and not os.path.exists(os.path.join(os.getcwd(), "storage", "u3", "context", "k-four", "coded.json")))
_prefs4["auxiliary_datasets"] = [_ath, _ctx4]            # the completion block resets the session's files to the executor's list
_res4c = {"aux_datasets": [_ath, _ctx4], "context": {"passages": 4}}
IV._coding_start("job-4", "s1", _res4c, _prefs4)
check("a completion read after the pass ended: the finished pass is reported and the codes file put back among the session's files; no call, no charge",
      _res4c["context"]["coding"]["status"] == "done" and _prefs4["auxiliary_datasets"] == [_ath, _ctx4, _codes4] and _bh.auxiliary_datasets[-1] == _codes4 and len(_calls4) == 2 and len(_charged) == 1, (_res4c["context"]["coding"], _prefs4))
IV.can_execute_chain = lambda a: {"ok": True, "data": {"allowed": False, "reason": "no funds"}}
_res5 = {"aux_datasets": [_ctx4], "context": {"passages": 4}}
IV._coding_start("job-5", "s1", _res5, {"auxiliary_datasets": [_ctx4]})
check("an account that may not run a query: the pass is skipped with the reason in the line, no call", _res5["context"]["coding"]["status"] == "skipped" and _res5["context"]["coding"]["line"] == "the context was not coded: no funds" and len(_calls4) == 2, _res5["context"])
IV.can_execute_chain = lambda a: {"ok": True, "data": {"allowed": True}}
# the reach and the window per tier (2026-11-08, docs/DATASETS_DESIGN.md §18): one place for the numbers, one clamp for every load
from datetime import date as _date
_t = _date(2026, 11, 8)
check("tier_days: free a year back and three months at a time, plus two years and six months, pro and local four years and a year, an unknown tier as free, each with its words",
      IV.tier_days("free") == (366, 92, "1 year", "3 months") and IV.tier_days("plus") == (731, 184, "2 years", "6 months") and IV.tier_days("pro") == (1461, 365, "4 years", "1 year") and IV.tier_days("local") == IV.tier_days("pro") and IV.tier_days("nope") == IV.tier_days("free") and IV.tier_days(None) == IV.tier_days("free"))
check("clamp_window: a calendar year passes whole (a leap year too); two years keep the end and move the start up a year, said; a window before the reach moves to its edge, said; an end after today moves to today; one before the reach is refused with the reason; a window of a day stands",
      IV.clamp_window(_date(2023, 1, 1), _date(2023, 12, 31), _t, 1461, 365) == (_date(2023, 1, 1), _date(2023, 12, 31), "") and IV.clamp_window(_date(2024, 1, 1), _date(2024, 12, 31), _t, 1461, 365)[2] == ""
      and IV.clamp_window(_date(2022, 1, 1), _date(2023, 12, 31), _t, 1461, 365) == (_date(2022, 12, 31), _date(2023, 12, 31), "the start moved to 2022-12-31 (up to 1 year at a time)")
      and IV.clamp_window(_date(2026, 1, 1), _date(2027, 1, 1), _t, 1461, 365) == (_date(2026, 1, 1), _date(2026, 11, 8), "the end moved to today")
      and IV.clamp_window(_date(2020, 1, 1), _date(2020, 6, 1), _t, 1461, 365) == (None, None, "the window is before the data your plan reaches (back to 2022-11-08)")
      and IV.clamp_window(_date(2026, 11, 7), _date(2026, 11, 8), _t, 366, 92) == (_date(2026, 11, 7), _date(2026, 11, 8), "") and IV.clamp_window(_date(2026, 11, 8), _date(2026, 11, 8), _t, 366, 92) == (_date(2026, 11, 7), _date(2026, 11, 8), ""))
IV.get_user_subscription = lambda *a, **k: {"ok": True, "data": {"compute_tier": "plus"}}
_wi = Flask("i"); _wi.secret_key = "i"; _wi.register_blueprint(IV.intervals_bp); _wic = _wi.test_client()
_lim = _wic.get("/intervals/get_data_limits").get_json()
check("/intervals/get_data_limits answers the plan's reach and window with their words, and max_days as the window for older readers",
      _lim == {"max_days": 184, "window_days": 184, "reach_days": 731, "window_label": "6 months", "reach_label": "2 years", "compute_tier": "plus"}, _lim)
IV.get_user_subscription = lambda *a, **k: {"ok": True, "data": {}}
# one athlete at a time on the Data tab, on the app's side of the cache's own load routes too (2026-10-29): a routine run taken
# from the cache goes through /cache/load_primary and /cache/load_auxiliary, never the loader's completion, and the session's
# list of files - the instance holds the same list - must follow the page's pills
sys.modules.pop("integrations.cache_manager", None)
import integrations.cache_manager as CM
_a0 = "/x/datasets/u3/intervals/i0/views/wellness_data_20260101_to_20260301.csv"; _a1 = "/x/datasets/u3/intervals/i1/views/wellness_data_20260101_to_20260301.csv"; _up = "/x/datasets/u3/upload.csv"
_p6 = {"auxiliary_datasets": [_a0, _ath, _up]}
_bi = B.BambooAI(df=None, df_id=None, user_id="u3", auxiliary_datasets=_p6["auxiliary_datasets"])
CM.cache_bp.bamboo_ai_instances = {"s6": _bi}
CM._one_athlete("s6", _p6, ""); _none = _p6["auxiliary_datasets"] == [_a0, _ath, _up]
CM._one_athlete("s6", _p6, "intervals/i0"); _own = _p6["auxiliary_datasets"] == [_a0, _ath, _up] and _bi.auxiliary_datasets is _p6["auxiliary_datasets"]
_mk = "/x/datasets/u3/abcdef012345/views/planned_workouts_20260101_to_20260301.csv"; _p6["auxiliary_datasets"].append(_mk)      # a loader's file an earlier load left under a key's mark
CM._one_athlete("s6", _p6, "intervals/i1"); _p6["auxiliary_datasets"].append(_a1)
check("the cache routes' one-athlete rule: a window file's athlete folder is read from its path (none for an upload or a file elsewhere; backslashes too); nobody's folder or the athlete's own changes nothing; another athlete's frame or file takes the first athlete's window files off the session's list and the instance's - a loader's file under a key's mark folder too - the same list still, so the file appended after lands in both - and leaves the files that are nobody's",
      CM._athlete_folder(_a0) == "intervals/i0" and CM._athlete_folder(_ath) == "" and CM._athlete_folder(_up) == "" and CM._athlete_folder("C:\\d\\u\\endura\\r9\\views\\f.csv") == "endura/r9"
      and _none and _own and _p6["auxiliary_datasets"] == [_ath, _up, _a1] and _bi.auxiliary_datasets == [_ath, _up, _a1] and _bi.auxiliary_datasets is _p6["auxiliary_datasets"], (_p6, _bi.auxiliary_datasets))

from bambooai.models import ModelManager as _MM
_mm = _MM.__new__(_MM)
_mm.config = {"agent_configs": [{"agent": "Analyst", "details": {"model": "x-ai/grok-4.7", "provider": "openrouter"}},
                                {"agent": "Reviewer", "details": {"model": "openai/gpt-5.6-sol", "provider": "openrouter"}}],
              "model_properties": {"x-ai/grok-4.7": {"prompt_tokens": 0.002, "completion_tokens": 0.006}, "gpt-5.6-sol": {"prompt_tokens": 0.002, "completion_tokens": 0.01}}}
check("pricing preflight: a seat whose model string has no model_properties entry (priced under another key) is named; a priced seat is not (2026-10-07: a Reviewer ran at $0.00 all run)",
      _mm.unpriced_seats() == [("Reviewer", "openai/gpt-5.6-sol")], _mm.unpriced_seats())
import logging as _lg
_mm.config = {"agent_configs": [{"agent": "Analyst", "details": {"model": "claude-opus-5.5", "provider": "anthropic"}}],
              "model_properties": {"claude-opus-5-5": {"prompt_tokens": 0.004, "completion_tokens": 0.02, "no_sampling": True}}}
class _Catch(_lg.Handler):
    def __init__(self): super().__init__(); self.lines = []
    def emit(self, r): self.lines.append(r.getMessage())
_h = _Catch(); _lg.getLogger("bambooai.models").addHandler(_h)
try:
    _mm._preflight_pricing()
finally:
    _lg.getLogger("bambooai.models").removeHandler(_h)
check("pricing preflight: a model string one character off an entry (claude-opus-5.5 for claude-opus-5-5) is named with the nearest entry, and the warning says the entry's facts do not apply (2026-10-08)",
      len(_h.lines) == 1 and "'claude-opus-5.5'" in _h.lines[0] and "The nearest entry is 'claude-opus-5-5' - a misspelling of it?" in _h.lines[0]
      and "effort levels, no_sampling" in _h.lines[0], _h.lines)
_om.display_results(chain_id="c3", answer="## r")
_events3 = []
while not _om.output_queue.empty(): _events3.append(_json.loads(_om.output_queue.get()))
check("generated datasets are not a right-pane tab: display_results sends no generated_datasets payload (the pane's pills carry the files, 2026-10-06) - and takes "
      "none (0346: the argument was for the manager outside the page)",
      "generated_datasets" not in _insp.signature(_WOM.display_results).parameters and not any(e.get('type') == 'generated_datasets' for e in _events3)
      and any(e.get('type') == 'answer' for e in _events3), [e.get('type') for e in _events3])
