"""Dictation: what the person says into the query box's microphone, written down (bambooai/dictation.py).

  GET  /dictate   {"available": whether what is said here can be written down, "seconds": the longest take}
  POST /dictate   the recording as the request's body, its Content-Type the format the browser recorded in
                  -> {"text": the words, '' where nothing was heard}; else {"message": why not, in plain words}

A take is no query: it is not counted towards the month's queries, and its cost is logged with the next model call
(bambooai.py, dictate). On the hosted edition it is refused where a query would be - the same answer, which the page
shows. The recording is passed on to the speech model and not kept."""
from flask import Blueprint, jsonify, request, session

from auth import requires_auth
from bambooai import dictation
from logger_config import get_logger
from routines_routes import _app
from usage_routes import _config

logger = get_logger(__name__)
dictation_bp = Blueprint('dictation', __name__)


@dictation_bp.route('/dictate', methods=['GET'])
@requires_auth
def available():
    """Whether the page shows its microphone: the configuration's Dictation seat can run. No instance is made for the
    answer - on the hosted edition that would start the person's container."""
    why = dictation.unavailable(_config())
    if why:
        logger.info("Dictation is off: %s", why)
    return jsonify({'available': not why, 'seconds': dictation.SECONDS}), 200


@dictation_bp.route('/dictate', methods=['POST'])
@requires_auth
def dictate():
    """A recording written down."""
    fmt = dictation.format_of(request.content_type)
    if not fmt:
        return jsonify({'message': 'This is not a recording the browser made.'}), 400
    if (request.content_length or 0) > dictation.MAX_BYTES:
        return jsonify({'message': 'The recording is too large.'}), 413
    audio = request.get_data()
    if not audio:
        return jsonify({'message': 'The recording is empty.'}), 400
    refusal = _app().query_refusal(count=False)
    if refusal is not None:
        return refusal
    try:
        return jsonify({'text': _app().get_bamboo_ai(session['session_id']).dictate(audio, fmt)}), 200
    except dictation.Failed as exc:
        logger.info("dictation: %s", exc)
        return jsonify({'message': str(exc)}), 502
    except Exception:                                        # noqa: BLE001
        logger.exception("dictation: the recording was not written down")
        return jsonify({'message': 'What you said was not written down: the server failed.'}), 500
