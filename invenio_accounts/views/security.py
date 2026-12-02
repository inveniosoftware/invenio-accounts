# SPDX-FileCopyrightText: 2017-2026 CERN.
# SPDX-FileCopyrightText: 2024 KTH Royal Institute of Technology.
# SPDX-FileCopyrightText: 2024 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Invenio user management and authentication."""

from flask import abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import login_required
from flask_security import current_user
from invenio_db import db
from invenio_i18n import gettext as _

from ..forms import ReauthSendForm, RevokeForm
from ..models import SessionActivity
from ..reauth import (
    ReauthError,
    confirm_reauth_link,
    get_reauth_action_text,
    get_reauth_link_next_url,
    is_safe_next_url,
    send_reauth_link,
)
from ..sessions import delete_session


@login_required
def security():
    """View for security page."""
    sessions = SessionActivity.query_by_user(user_id=current_user.get_id()).all()
    current_session = None
    for index, session in enumerate(sessions):
        if SessionActivity.is_current(session.sid_s):
            current_session = session
            del sessions[index]

    # If the current session is still `None`, filter it out
    sessions = [current_session] + sessions if current_session is not None else sessions

    return render_template(
        current_app.config["ACCOUNTS_SETTINGS_SECURITY_TEMPLATE"],
        formclass=RevokeForm,
        sessions=sessions,
        is_current=SessionActivity.is_current,
    )


@login_required
def revoke_session():
    """Revoke a session."""
    form = RevokeForm(request.form)
    if not form.validate_on_submit():
        abort(403)

    sid_s = form.data["sid_s"]
    if (
        db.session.query(SessionActivity)
        .filter_by(user_id=current_user.get_id(), sid_s=sid_s)
        .count()
        == 1
    ):
        delete_session(sid_s=sid_s)
        db.session.commit()
        if not SessionActivity.is_current(sid_s=sid_s):
            # if it's the same session doesn't show the message, otherwise
            # the session will be still open without the database record
            flash(
                _("Session %(sid_s)s successfully removed.") % {"sid_s": sid_s},
                "success",
            )
    else:
        flash(_("Unable to remove the session %(sid_s)s.") % {"sid_s": sid_s}, "error")
    return redirect(url_for("invenio_accounts.security"))


@login_required
def reauth_send():
    """Email a link that unlocks the page the button was on.

    The page shows "Check your email" afterwards, so there is no flash
    message when it works.
    """
    form = ReauthSendForm(prefix="reauth")
    if not form.validate_on_submit():
        abort(400)

    next_url = form.next.data
    if not is_safe_next_url(next_url):
        next_url = "/"

    try:
        send_reauth_link(next_url, form.action.data)
    except ReauthError as error:
        flash(str(error), category="error")

    return redirect(next_url)


@login_required
def reauth_confirm():
    """Unlock the pages with the link from the email, then go back to the page."""
    token = request.args.get("token", "")
    link = confirm_reauth_link(token)

    if link is None:
        flash(
            _(
                "This link doesn't work. It may have expired or been used "
                "already, or it was opened in another browser. Send a new link "
                "from the page you want to change."
            ),
            category="error",
        )
        next_url = get_reauth_link_next_url()
        if not is_safe_next_url(next_url):
            next_url = "/"
        return redirect(next_url)

    action_text = get_reauth_action_text(link["action"])
    flash(
        _("Thanks, it's you. You can now %(action)s.", action=action_text),
        category="success",
    )

    next_url = link["next"]
    if not is_safe_next_url(next_url):
        next_url = "/"
    return redirect(next_url)
