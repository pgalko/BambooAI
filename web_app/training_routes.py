"""Training mode's two routes for the Dataset cache dialog (docs/TRAINING_DESIGN.md, section 8): what is locked, and
lock what is on the Data tab. web_app/app.py registers them only where training mode is on, so a normal installation
and the hosted service do not have them. The routes are thin: what is on the Data tab is taken, and written as a
dataset, by bambooai/training.py."""
from flask import Blueprint, jsonify, request, session

from auth import requires_auth
from bambooai import training
from logger_config import get_logger

logger = get_logger(__name__)
training_bp = Blueprint('training', __name__)


@training_bp.route('/training/datasets', methods=['GET'])
@requires_auth
def locked_datasets():
    return jsonify({'datasets': training.locked()}), 200


@training_bp.route('/training/lock', methods=['POST'])
@requires_auth
def lock_data_tab():
    from app import bamboo_ai_instances
    host = bamboo_ai_instances.get(session.get('session_id'))
    name = str((request.get_json(silent=True) or {}).get('name') or '').strip()
    try:
        if host is None:
            raise ValueError("There is nothing on the Data tab to lock.")
        described = training.lock_data_tab(host, name)
    except ValueError as exc:                                   # the sentence to show
        return jsonify({'message': str(exc)}), 400
    except Exception as exc:                                    # noqa: BLE001
        logger.exception("training: the lock of %r failed", name)
        return jsonify({'message': f'The dataset could not be locked: {exc}'}), 500
    return jsonify({'message': f"Locked as {described['name']}.", 'datasets': training.locked()}), 200
