from flask import Blueprint, Response, abort, flash, json, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from . import db
from .models import COLOURS, MAX_BODY, MAX_TITLE, Note, now

views = Blueprint('views', __name__)


@views.app_context_processor
def note_options():
    return {'colours': COLOURS, 'max_title': MAX_TITLE, 'max_body': MAX_BODY}


def own_note(note_id):
    """The visitor's note, or a 404. Never reveals that someone else's exists."""
    return Note.query.filter_by(id=note_id, user_id=current_user.id).first_or_404()


def read_form(note):
    """Copy the submitted form onto a note. Returns an error message or None."""
    title = request.form.get('title', '').strip()
    body = request.form.get('note', '').strip()
    colour = request.form.get('colour', 'blush')
    note.title, note.data = title, body
    note.colour = colour if colour in COLOURS else 'blush'
    if not body:
        return 'Write something before saving.'
    if len(title) > MAX_TITLE or len(body) > MAX_BODY:
        return f'Keep titles under {MAX_TITLE} characters and notes under {MAX_BODY:,}.'
    return None


def list_notes(archived):
    search = request.args.get('q', '').strip()
    colour = request.args.get('colour', '')
    query = Note.query.filter_by(user_id=current_user.id, archived=archived)
    if search:
        query = query.filter(
            db.or_(
                Note.title.icontains(search, autoescape=True),
                Note.data.icontains(search, autoescape=True),
            )
        )
    if colour in COLOURS:
        query = query.filter_by(colour=colour)
    notes = query.order_by(Note.pinned.desc(), Note.updated.desc(), Note.id.desc()).all()
    return render_template('notes.html', notes=notes, archived=archived, search=search, colour=colour)


@views.get('/')
def home():
    if not current_user.is_authenticated:
        return render_template('landing.html')
    return list_notes(archived=False)


@views.get('/archive')
@login_required
def archive():
    return list_notes(archived=True)


@views.route('/notes/new', methods=['GET', 'POST'])
@login_required
def new_note():
    note = Note(title='', data='', colour='blush')
    if request.method == 'POST':
        problem = read_form(note)
        if not problem:
            note.user_id = current_user.id
            db.session.add(note)
            db.session.commit()
            flash('Note added.', category='success')
            return redirect(url_for('views.home'))
        flash(problem, category='error')
    return render_template('edit.html', note=note)


@views.route('/notes/<int:note_id>', methods=['GET', 'POST'])
@login_required
def edit_note(note_id):
    note = own_note(note_id)
    if request.method == 'POST':
        # Without autoflush, a rejected edit is never written to the database.
        with db.session.no_autoflush:
            problem = read_form(note)
        if not problem:
            note.updated = now()
            db.session.commit()
            flash('Note saved.', category='success')
            return redirect(url_for('views.archive' if note.archived else 'views.home'))
        flash(problem, category='error')
        db.session.expunge(note)
    return render_template('edit.html', note=note)


@views.post('/notes/<int:note_id>/<action>')
@login_required
def note_action(note_id, action):
    note = own_note(note_id)
    origin = 'views.archive' if note.archived else 'views.home'
    if action == 'pin':
        note.pinned = not note.pinned
    elif action == 'archive':
        note.archived = not note.archived
        note.pinned = False
        flash('Note archived.' if note.archived else 'Note restored.', category='success')
    elif action == 'delete':
        db.session.delete(note)
        flash('Note deleted.', category='success')
    else:
        abort(404)
    db.session.commit()
    return redirect(url_for(origin))


@views.get('/export')
@login_required
def export():
    notes = [
        {
            'title': note.title,
            'note': note.data,
            'colour': note.colour,
            'pinned': note.pinned,
            'archived': note.archived,
            'created': note.created.isoformat(timespec='seconds'),
            'updated': note.updated.isoformat(timespec='seconds'),
        }
        for note in Note.query.filter_by(user_id=current_user.id).order_by(Note.id)
    ]
    return Response(
        json.dumps(notes, indent=2, ensure_ascii=False, sort_keys=False),
        mimetype='application/json',
        headers={'Content-Disposition': 'attachment; filename=blush-notes.json'},
    )
