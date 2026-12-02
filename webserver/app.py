"""Local funnel catalogue and configuration editor."""
import os
import secrets
import threading
from urllib.parse import urlsplit
from flask import Flask, abort, jsonify, render_template, request, session, send_from_directory
from funnel_config import ROOT, SCHEMAS, load, save, validate, part_id

app = Flask(__name__)
app.json.sort_keys = False
app.secret_key = os.environ.get('FUNNEL_SECRET_KEY') or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Strict', MAX_CONTENT_LENGTH=16384)
lock = threading.Lock()
build_lock = threading.Lock()
build_status = {'state': 'idle', 'message': ''}

@app.before_request
def protect():
    # This is a local workshop tool, not a multi-user service.
    if request.remote_addr not in ('127.0.0.1', '::1'):
        abort(403)
    if urlsplit('//' + request.host).hostname not in ('localhost', '127.0.0.1', '::1'):
        abort(403)
    if request.method in ('POST', 'PATCH', 'DELETE'):
        token = request.headers.get('X-CSRF-Token', '')
        if not token or not secrets.compare_digest(token, session.get('csrf', '')):
            abort(403)

@app.get('/')
def index():
    session.setdefault('csrf', secrets.token_urlsafe(32))
    items = load()
    rendered = {item['name'] for item in items if (ROOT/'parts'/part_id(item)/'3dpr_presentation.png').is_file()}
    identifiers = {item['name']: part_id(item) for item in items}
    return render_template('index.html', items=items, schemas=SCHEMAS, csrf=session['csrf'], rendered=rendered, identifiers=identifiers)

@app.post('/api/funnels')
def create():
    try:
        item = validate(request.get_json())
        if not build_lock.acquire(blocking=False):
            return jsonify(error='Generation is running; wait for it to finish before saving'), 409
        try:
            with lock:
                items = load()
                items.append(item)
                save(items)
        finally:
            build_lock.release()
        return jsonify({**item, 'part_id': part_id(item)}), 201
    except (ValueError, TypeError) as exc:
        return jsonify(error=str(exc)), 400
    except OSError as exc:
        return jsonify(error=f'Unable to save configuration: {exc}'), 500

@app.patch('/api/funnels/<name>')
def update(name):
    try:
        payload = request.get_json()
        if not isinstance(payload, dict) or set(payload) != {'field', 'value'}:
            raise ValueError('Expected a field and value')
        if not build_lock.acquire(blocking=False):
            return jsonify(error='Generation is running; wait for it to finish before saving'), 409
        try:
            with lock:
                items = load()
                item = next((x for x in items if x['name'] == name), None)
                if item is None: abort(404)
                field = payload['field']
                if field not in SCHEMAS[item['type']] and field != 'taxonomy_name': raise ValueError('This field cannot be edited')
                if field == 'flare' and item['type'] == 'gridfinity': raise ValueError('Gridfinity flare is calculated from height')
                item[field] = payload['value']
                item = validate(item)
                save(items)
        finally:
            build_lock.release()
        return jsonify({**item, 'part_id': part_id(item)})
    except (ValueError, TypeError) as exc:
        return jsonify(error=str(exc)), 400
    except OSError as exc:
        return jsonify(error=f'Unable to save configuration: {exc}'), 500

@app.get('/files/<name>/<filename>')
def part_file(name, filename):
    item = next((item for item in load() if item['name'] == name), None)
    if filename not in ('3dpr.stl', '3dpr.scad', 'working.yaml', 'dimensioned.svg', 'dimensioned.pdf', 'dimensioned.png', '3dpr_presentation.png') or item is None:
        abort(404)
    return send_from_directory(ROOT / 'parts' / part_id(item), filename, as_attachment=True)

@app.get('/preview/<name>')
def preview(name):
    item = next((item for item in load() if item['name'] == name), None)
    if item is None: abort(404)
    return send_from_directory(ROOT / 'parts' / part_id(item), '3dpr_presentation.png')

@app.get('/api/build')
def build_state():
    return jsonify(build_status)

@app.post('/api/build')
def build():
    if not build_lock.acquire(blocking=False):
        return jsonify(error='Generation is already running'), 409
    build_status.update(state='running', message='Generating models…')
    def run_build():
        try:
            import working
            working.run()
            build_status.update(state='done', message='Models generated')
        except (Exception, SystemExit) as exc:
            app.logger.exception('Generation failed')
            build_status.update(state='error', message=str(exc))
        finally:
            build_lock.release()
    threading.Thread(target=run_build, daemon=True).start()
    return jsonify(build_status), 202

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5701, debug=False)
