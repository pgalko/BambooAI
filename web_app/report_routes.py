"""The report of a finished analysis changed by hand (analyst/edit.py): the Answer tab's Edit opens the text a
selection stands in, and Save keeps the report as the person left it. No analysis starts and no model is called.

  GET  /report/<thread_id>/<chain_id>   {"report": the report as the page draws it and changes it - {technical: {text,
                                         under}, plain: {text, under} or null, edited, title, sources}} (edit.view()),
                                         or {"report": null} where the record holds no report of that analysis
  POST /report/edit                     {thread_id, chain_id, version: technical | plain, text: that version whole,
                                         as_of: the stamp of the report the page read} -> {"report": ...} as it now
                                         stands; 400 {"error": ...} with the reason where nothing was kept

An edit is no query: nothing is authorised, counted or charged. The saved analyses are read again behind the request,
so that what is remembered of the analysis is the report as it now reads (analyst/memory.py)."""
from flask import Blueprint, jsonify, request, session

from analyst import edit, memory
from analyst.notebook import NotebookStore
from auth import requires_auth
from logger_config import get_logger
from routines_routes import _app

logger = get_logger(__name__)
report_bp = Blueprint('report', __name__)


@report_bp.route('/report/<thread_id>/<chain_id>', methods=['GET'])
@requires_auth
def report_kept(thread_id, chain_id):
    """The report of an analysis as the record holds it, for the page to change: read from the thread's record, which
    the instance writes after every change."""
    nb = NotebookStore(_app().user_path('storage')).read(thread_id)
    run = nb.runs.get(str(chain_id))
    return jsonify({'report': edit.view(nb, run) if edit.reported(run) else None}), 200


@report_bp.route('/report/edit', methods=['POST'])
@requires_auth
def report_edit():
    """One version of a finished analysis' report, kept as the person left it."""
    data = request.json or {}
    if data.get('thread_id') is None or data.get('chain_id') is None:
        return jsonify({'error': 'The thread and the chain are needed.'}), 400
    instance = _app().get_bamboo_ai(session['session_id'])
    try:
        kept = instance.edit_report(data['thread_id'], data['chain_id'], data.get('version'), data.get('text'), data.get('as_of'))
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    if kept is None:
        return jsonify({'error': edit.NOT_REPORTED}), 400
    memory.refresh_soon(_app().user_path('storage'))
    return jsonify({'report': kept}), 200
