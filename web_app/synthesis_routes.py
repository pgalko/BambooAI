"""The synthesis of a thread (analyst/synthesis.py; docs/SYNTHESIS_DESIGN.md): the routes of its three steps, and the
document as it is kept.

  GET  /synthesis/<thread_id>           {"synthesis": the record - the marks, the reasons, the outline, the person's
                                        instructions and the document -, {} where the thread has none}
  GET  /synthesis/<thread_id>/figures   {"figures": {plot: its figure}}: the plots the document shows, as the page sent them
  POST /synthesis/pick                  {thread_id, chains: [{n, id, plots}], again} - as a stream: the chains as the
                                        synthesis reads them and the marks, suggested by a model call the first time or
                                        when asked again, with the instructions as kept:
                                        {"synthesis": {"chains", "picks", "why", "instructions"}}
  POST /synthesis/outline               {thread_id, chains, picks, again, instructions} - as a stream: the marks and the
                                        instructions kept, and the outline, made where there is none, the marks changed
                                        since it was made, or when asked again - under the instructions:
                                        {"synthesis": {"outline"}}
  POST /synthesis/write                 {thread_id, chains, picks, outline, figures, instructions} - as a stream: how far
                                        the writing is, {"type": "synthesis_progress", done, of}, then
                                        {"synthesis": the record}

A step that fails answers {"synthesis": {"error": the reason}}. The marks are kept from the first step on, so the
dialog opens where it was left; so are the person's instructions for the document (0386), as the page last sent
them - with an outline, or with the writing. Suggesting and outlining are authorised as a query is and not counted; the writing is
counted - on the hosted edition a synthesis is one query - and its calls, the earlier ones of the same synthesis with
them, are charged when it ends; a synthesis left unwritten, when the session ends (bambooai.py, synthesis).
"""
from flask import Blueprint, jsonify, request, session

from analyst import synthesis
from analyst.architect import Failed
from auth import requires_auth
from logger_config import get_logger
from routines_routes import _app, _stream

logger = get_logger(__name__)
synthesis_bp = Blueprint('synthesis', __name__)


def _store():
    return synthesis.SynthesisStore(_app().user_path('storage'))


def _asked():
    """The request's thread and chains, checked: (thread, chains, data), or (None, None, the 400 answer)."""
    data = request.json or {}
    thread, chains = data.get('thread_id'), synthesis.listed(data.get('chains'))
    if thread is None or not chains:
        return None, None, (jsonify({'error': 'The thread and its chains are needed.'}), 400)
    return str(thread), chains, data


def _step(thread, work, failed, settle=False):
    """A step, streamed: `work(llm, nb, progress)` on the instance (bambooai.py, synthesis); `settle`: the writing.
    `failed`: what the person is told where it fails for another reason than the model's reply."""
    instance = _app().get_bamboo_ai(session['session_id'])

    def run():
        try:
            return {'synthesis': instance.synthesis(thread, work, settle=settle)}
        except Failed as exc:
            return {'synthesis': {'error': str(exc)}}
        except Exception as exc:                             # noqa: BLE001
            logger.exception("synthesis: the step failed")
            return {'synthesis': {'error': f'{failed}: {str(exc)[:300]}'}}
    return _stream(instance, run)


@synthesis_bp.route('/synthesis/<thread_id>', methods=['GET'])
@requires_auth
def kept(thread_id):
    """The thread's synthesis as it is kept; {} where it has none."""
    return jsonify({'synthesis': _store().read(thread_id)}), 200


@synthesis_bp.route('/synthesis/<thread_id>/figures', methods=['GET'])
@requires_auth
def figures(thread_id):
    """The plots the thread's synthesis shows."""
    return jsonify({'figures': _store().figures(thread_id)}), 200


@synthesis_bp.route('/synthesis/pick', methods=['POST'])
@requires_auth
def pick():
    """The chains and their marks: suggested the first time - and when asked again -, else as the person left them.
    With them, the person's instructions for the document as the record keeps them (0386): the dialog opens with
    what it was left with."""
    thread, chains, data = _asked()
    if thread is None:
        return data
    store = _store()
    record = store.read(thread)
    again = bool(data.get('again')) or not record.get('picks')
    if again:
        refused = _app().query_refusal(count=False)
        if refused is not None:
            return refused

    def work(llm, nb, progress):
        mat = synthesis.material(nb, chains)
        if again:
            made = synthesis.suggest(llm, mat, _first(nb, mat))
            record.update(picks=made['picks'], why=made['why'])
            store.write(thread, record)
        return {'chains': mat, 'picks': synthesis.clean(record.get('picks'), mat), 'why': record.get('why') or {},
                'instructions': synthesis.instructed(record.get('instructions'))}
    return _step(thread, work, 'The chains could not be marked')


@synthesis_bp.route('/synthesis/outline', methods=['POST'])
@requires_auth
def outline():
    """The outline: made where there is none, the marks changed since it was made, or when asked again - then under
    the person's instructions for the document, which the record keeps as the page last sent them (0386)."""
    thread, chains, data = _asked()
    if thread is None:
        return data
    store = _store()
    record = store.read(thread)
    refused = _app().query_refusal(count=False)
    if refused is not None:
        return refused

    def work(llm, nb, progress):
        mat = synthesis.material(nb, chains)
        picks = synthesis.clean(data.get('picks'), mat)
        record['picks'] = picks
        record['instructions'] = synthesis.instructed(data.get('instructions'))
        if data.get('again') or not record.get('outline') or record.get('made_for') != synthesis.fingerprint(picks):
            record.update(outline=synthesis.plan(llm, mat, picks, _first(nb, mat), record['instructions'])['outline'], made_for=synthesis.fingerprint(picks))
        store.write(thread, record)
        return {'outline': record['outline']}
    return _step(thread, work, 'The outline could not be made')


@synthesis_bp.route('/synthesis/write', methods=['POST'])
@requires_auth
def write():
    """The document, written from the marks and the outline as the person left them, under their instructions for it
    where they gave any (0386); the plots it shows kept with it. The writing is the synthesis's query."""
    thread, chains, data = _asked()
    if thread is None:
        return data
    store = _store()
    record = store.read(thread)
    refused = _app().query_refusal()
    if refused is not None:
        return refused

    def work(llm, nb, progress):
        mat = synthesis.material(nb, chains)
        picks = synthesis.clean(data.get('picks'), mat)
        plan = synthesis.held(data.get('outline'), mat, picks)
        instructions = synthesis.instructed(data.get('instructions'))
        doc = synthesis.write(llm, mat, picks, plan, progress, instructions)
        store.keep_figures(thread, synthesis.figures_of(data.get('figures'), doc))
        record.update(picks=picks, outline=plan, made_for=synthesis.fingerprint(picks), document=doc, instructions=instructions)
        store.write(thread, record)
        return record
    return _step(thread, work, 'The synthesis was not written', settle=True)


def _first(nb, mat):
    """The question the thread grew from: the first chain's."""
    first = min((nb.runs[c['id']] for c in mat), key=lambda r: r.created, default=None)
    return first.question if first is not None else ''
