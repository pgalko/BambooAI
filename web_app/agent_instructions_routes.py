"""
Flask blueprint for agent instructions functionality
"""

import json
import os
from flask import request, Blueprint, jsonify
from auth import requires_auth, get_current_user_id
from logger_config import get_logger
from bambooai import token_view

agent_instructions_bp = Blueprint('agent_instructions', __name__)
logger = get_logger(__name__)

@agent_instructions_bp.route('/api/agent-instructions/<chain_id>/<agent_name>', methods=['GET'])
@requires_auth
def get_agent_instructions(chain_id, agent_name):
    """Get system and user instructions for a specific agent in a chain"""
    try:
        user_id = get_current_user_id()
        if '|' in user_id:
            user_id = user_id.split('|')[1]
        
        # Load the log file
        log_path = os.path.join('logs', user_id, 'bambooai_run_log.json')
        
        if not os.path.exists(log_path):
            return jsonify({'error': 'Log file not found'}), 404
        
        with open(log_path, 'r') as f:
            log_data = json.load(f)
        
        # Find the matching chain and agent - the nth call of that seat in the chain (2026-09-10: ?call=n;
        # the pane's cards are numbered in the same order the log records the calls; default the first)
        try:
            wanted = max(1, int(request.args.get('call', 1)))
        except (TypeError, ValueError):
            wanted = 1
        # the Pathfinder was the Architect until 2.9: its calls before are in the log under that name, one count over both
        names = {'Pathfinder', 'Architect'} if agent_name in ('Pathfinder', 'Architect') else {agent_name}
        matches = [e for e in log_data if str(e.get('chain_id')) == str(chain_id) and e.get('agent') in names and e.get('messages')]
        if matches:
            entry = matches[min(wanted, len(matches)) - 1]
            for entry in [entry]:
                messages = entry.get('messages', [])
                
                # Find system message (first message with role='system', or first message if no system role)
                system_prompt = ''
                if messages:
                    if messages[0].get('role') == 'system':
                        system_prompt = messages[0].get('content', '')
                    else:
                        # No system role, first message might be user
                        system_prompt = ''
                
                # Find last user message (searching backwards); a content list - the text with a picture beside it (the plot
                # the person asked about, 2026-10-13) - shows its text parts and a line for the picture
                user_prompt = ''
                for i in range(len(messages) - 1, -1, -1):
                    msg = messages[i]
                    if msg.get('role') != 'user':
                        continue
                    content = msg.get('content')
                    if isinstance(content, str):
                        user_prompt = content
                        break
                    if isinstance(content, list):
                        parts = []
                        for part in content:
                            if not isinstance(part, dict):
                                continue
                            if part.get('type') == 'text':
                                parts.append(str(part.get('text') or ''))
                            elif part.get('type') in ('image_url', 'image'):
                                parts.append('[a picture was attached to this message: the figure the person asked about]')
                        user_prompt = "\n\n".join(parts)
                        break
                
                # what the seat wrote back (0422, docs/TOKEN_VIEW_DESIGN.md): the call's reply as the run log holds it -
                # its text, nothing of the thinking, which the log does not keep; '' where the call has none, and a
                # reply that is not text as JSON
                reply = entry.get('content')
                reply = reply if isinstance(reply, str) else '' if reply is None else json.dumps(reply, ensure_ascii=False, default=str)
                # the call's tokens, where the token view kept them (0423): its thinking and its reply token by token,
                # each with the share the model gave it and the choices it had; null where none were kept
                tokens = token_view.read(os.path.join('logs', user_id), chain_id, entry.get('token_view'))

                return jsonify({
                    'success': True,
                    'agent': agent_name,
                    'system': system_prompt,
                    'user': user_prompt,
                    'reply': reply,
                    'tokens': tokens,
                    # a choice of these tokens can be gone on from (0425): the mark names their line to the request that starts
                    # the branch, and the page offers it while the token view is switched on
                    'mark': entry.get('token_view') if tokens else None,
                    'branch': bool(tokens) and token_view.on(),
                    'timestamp': entry.get('timestamp'),
                    'model': entry.get('model'),
                    'call': min(wanted, len(matches)),
                    'calls': len(matches)
                }), 200
        
        return jsonify({'error': 'Agent instructions not found'}), 404
        
    except Exception as e:
        logger.error(f"Error fetching agent instructions: {str(e)}")
        return jsonify({'error': 'Failed to fetch agent instructions'}), 500