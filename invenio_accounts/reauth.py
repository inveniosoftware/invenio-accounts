# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Ask logged-in users to confirm it's them before sensitive changes.

Pages with sensitive settings (email, password, linked accounts, API tokens)
stay locked until the user confirms it's them. A box at the top of the page
has a button that emails the user a one-time link. The link brings them back
to the same page, now unlocked.

This works the same for every way of logging in (local account or any
external identity provider). A script running in the user's browser can't do
it, because it needs access to the user's mailbox.

The link works once, only in the browser session that asked for it, and
expires after :data:`~invenio_accounts.config.ACCOUNTS_REAUTH_LINK_TTL`. The
pages then stay unlocked for
:data:`~invenio_accounts.config.ACCOUNTS_REAUTH_WINDOW`. Logging in or out
locks them again.

Lock the requests that change something (the page itself still shows):

.. code-block:: python

    from flask_login import login_required
    from invenio_accounts.reauth import reauth_required

    @blueprint.route("/tokens/new/", methods=["GET", "POST"])
    @login_required
    @reauth_required(methods=["POST"])
    def token_new():
        ...

Lock a JSON endpoint. It answers ``403`` instead of redirecting:

.. code-block:: python

    from invenio_accounts.reauth import reauth_required_api

    @blueprint.route("/repositories/<repository_id>/enable", methods=["POST"])
    @login_required
    @reauth_required_api()
    def enable_repository(repository_id):
        ...

Show the box at the top of the page, and disable the form while the page is
locked:

.. code-block:: jinja

    {% from "invenio_accounts/settings/reauth_box.html" import reauth_box %}

    {{ reauth_box("applications", _("Manage applications")) }}

    {%- set locked = is_reauth_locked() %}
    <button class="ui button" {% if locked %}disabled{% endif %}>...</button>
"""

import secrets
from datetime import datetime, timezone
from functools import wraps
from urllib.parse import urlsplit

from flask import current_app, flash, jsonify, redirect, request, session, url_for
from flask_security import current_user
from flask_security.utils import send_mail, validate_redirect_url
from invenio_i18n import gettext as _
from itsdangerous import BadSignature, URLSafeTimedSerializer

from .forms import ReauthSendForm
from .limiter import enforce_reauth_send_limit

SESSION_REAUTH_AT_KEY = "_accounts_reauth_at"
"""Session key storing when the user last confirmed it's them."""

SESSION_REAUTH_LINK_KEY = "_accounts_reauth_link"
"""Session key storing the emailed link that was not used yet."""

TOKEN_SALT = "invenio-accounts-reauth"
"""Salt for signing the links.

It keeps these tokens apart from other values signed with ``SECRET_KEY``,
the same way Flask-Security does for its own tokens.
"""


class ReauthError(Exception):
    """Error raised when a confirmation link can't be sent."""


def _now():
    return datetime.now(timezone.utc).timestamp()


def _user_id():
    return str(current_user.get_id())


def is_reauth_enabled():
    """Return whether pages ask users to confirm it's them."""
    return current_app.config["ACCOUNTS_REAUTH_ENABLED"]


def is_reauth_fresh():
    """Return whether the current user recently confirmed it's them.

    Always ``True`` when :data:`~invenio_accounts.config.ACCOUNTS_REAUTH_ENABLED`
    is ``False``.
    """
    if not is_reauth_enabled():
        return True
    if not current_user.is_authenticated:
        return False

    confirmation = session.get(SESSION_REAUTH_AT_KEY)
    if not confirmation:
        return False

    if confirmation["user_id"] != _user_id():
        return False

    window = current_app.config["ACCOUNTS_REAUTH_WINDOW"].total_seconds()
    seconds_since_confirmation = _now() - confirmation["at"]
    return seconds_since_confirmation <= window


def is_reauth_locked():
    """Return whether sensitive pages are locked for the current user.

    Templates use it to disable fields and buttons. It's the opposite of
    :func:`is_reauth_fresh`.
    """
    return not is_reauth_fresh()


def clear_reauth(*args, **kwargs):
    """Forget the confirmation and any link that wasn't used yet.

    Connected to the login and logout signals, so logging in never counts as
    confirming.
    """
    session.pop(SESSION_REAUTH_AT_KEY, None)
    session.pop(SESSION_REAUTH_LINK_KEY, None)


def is_safe_next_url(url):
    """Return whether ``url`` is a path on this site that we can redirect to.

    For example ``/account/settings/email/`` is safe, while
    ``https://evil.org/`` and ``//evil.org/`` are not.
    """
    if not url or not url.startswith("/") or url.startswith("//") or "\\" in url:
        return False

    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        return False
    return validate_redirect_url(url)


def _local_referrer():
    """Return the path of the page the request came from, if it's on this site.

    For example ``/account/settings/applications/`` for a request sent from
    ``https://zenodo.org/account/settings/applications/``. Returns ``None``
    when there is no referrer or it's another site.
    """
    if not request.referrer:
        return None

    referrer = urlsplit(request.referrer)
    this_site = urlsplit(request.host_url)
    if referrer.netloc != this_site.netloc:
        return None

    path = referrer.path
    if referrer.query:
        path = f"{path}?{referrer.query}"
    if not is_safe_next_url(path):
        return None
    return path


def _current_page():
    """Return the path and query of the current page.

    For example ``/oauth/authorize?client_id=abc&scope=user%3Aemail``.
    """
    page = request.path
    if request.query_string:
        query = request.query_string.decode()
        page = f"{page}?{query}"
    return page


def reauth_redirect(next_url=None):
    """Send the user back to the page with the box, to confirm it's them.

    Used when a locked request arrives anyway, for example from a page that
    was open before the confirmation expired.

    :param next_url: Local URL of the page with the box. Defaults to the page
        the request came from, and then to the front page. Unsafe URLs are
        ignored.
    """
    if not is_safe_next_url(next_url):
        next_url = _local_referrer()
    if not next_url:
        next_url = "/"

    flash(
        _(
            "For your security, confirm it's you before making this change. "
            "Use the button at the top of the page."
        ),
        category="warning",
    )
    return redirect(next_url)


def reauth_locked_response():
    """Return the ``403`` JSON answer for a locked API request.

    For example::

        {"status": 403, "message": "For your security, confirm it's you ..."}
    """
    message = _(
        "For your security, confirm it's you before making this change. "
        "Reload the page and use the button at the top of it."
    )
    response = jsonify({"status": 403, "message": message})
    response.status_code = 403
    return response


def _is_locked_request(locked_methods):
    """Return whether this request needs a confirmation it doesn't have.

    :param locked_methods: Upper-case HTTP methods to lock, or ``None`` for all.
    """
    if locked_methods is not None and request.method not in locked_methods:
        return False

    if not current_user.is_authenticated:
        return False

    return not is_reauth_fresh()


def _upper_case_methods(methods):
    """Return ``methods`` in upper case, for example ``["POST"]``.

    ``None`` means all methods and stays ``None``.
    """
    if methods is None:
        return None

    upper_case = []
    for method in methods:
        upper_case.append(method.upper())
    return upper_case


def reauth_required(methods=None):
    """Lock a view until the user confirms it's them.

    A locked request is not run. The user goes back to the page with the
    box (see :func:`reauth_redirect`).

    :param methods: HTTP methods to lock. Defaults to all methods.
    """
    locked_methods = _upper_case_methods(methods)

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if _is_locked_request(locked_methods):
                return reauth_redirect()
            return f(*args, **kwargs)

        return decorated

    return decorator


def reauth_required_api(methods=None):
    """Lock a JSON endpoint until the user confirms it's them.

    A locked request is not run and gets :func:`reauth_locked_response`.

    :param methods: HTTP methods to lock. Defaults to all methods.
    """
    locked_methods = _upper_case_methods(methods)

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if _is_locked_request(locked_methods):
                return reauth_locked_response()
            return f(*args, **kwargs)

        return decorated

    return decorator


def get_reauth_action_text(action):
    """Return the text that says what the user wants to do.

    For example ``"change your email address"`` for ``"email"``. Unknown
    actions get a general text, so a request can't choose what the email says.

    :param action: Key in :data:`~invenio_accounts.config.ACCOUNTS_REAUTH_ACTIONS`.
    """
    actions = current_app.config["ACCOUNTS_REAUTH_ACTIONS"]
    if action in actions:
        return str(actions[action])
    return _("make changes to your account")


def _link_serializer():
    """Return the serializer that signs and checks the links."""
    secret_key = current_app.config["SECRET_KEY"]
    return URLSafeTimedSerializer(secret_key, salt=TOKEN_SALT)


def _link_ttl_seconds():
    return current_app.config["ACCOUNTS_REAUTH_LINK_TTL"].total_seconds()


def get_reauth_link_ttl_minutes():
    """Return how many minutes the emailed link works, for example ``15``."""
    return int(_link_ttl_seconds() // 60)


def send_reauth_link(next_url, action):
    """Email the current user a link that unlocks the page ``next_url``.

    Sending a new link makes the previous one stop working.

    :param next_url: Local URL of the page to unlock.
    :param action: Key in :data:`~invenio_accounts.config.ACCOUNTS_REAUTH_ACTIONS`
        that says what the user wants to do.
    :raises ReauthError: If the user has no email address or asked for too
        many links.
    """
    email = current_user.email
    if not email:
        raise ReauthError(
            _(
                "Your account has no email address. Please add one or contact "
                "support to continue."
            )
        )

    allowed, message = enforce_reauth_send_limit(current_user)
    if not allowed:
        raise ReauthError(str(message))

    # The nonce ties the link to this session and lets it work only once
    nonce = secrets.token_urlsafe(16)
    session[SESSION_REAUTH_LINK_KEY] = {
        "user_id": _user_id(),
        "nonce": nonce,
        "next": next_url,
        "action": action,
        "sent_at": _now(),
    }

    token = _link_serializer().dumps({"user_id": _user_id(), "nonce": nonce})
    link = url_for("invenio_accounts.reauth_confirm", token=token, _external=True)

    send_mail(
        str(current_app.config["ACCOUNTS_REAUTH_EMAIL_SUBJECT"]),
        email,
        "reauth_link",
        user=current_user,
        link=link,
        action_text=get_reauth_action_text(action),
        ttl_minutes=get_reauth_link_ttl_minutes(),
    )


def _get_unexpired_link():
    """Return the emailed link of this session, if it still works.

    For example ``{"user_id": "1", "nonce": "...", "next": "/account/settings/email/",
    "action": "email", "sent_at": 1764670000.0}``, or ``None``.
    """
    link = session.get(SESSION_REAUTH_LINK_KEY)
    if not link or link["user_id"] != _user_id():
        return None

    seconds_since_sent = _now() - link["sent_at"]
    if seconds_since_sent > _link_ttl_seconds():
        return None
    return link


def is_reauth_link_sent_for(path):
    """Return whether a link that unlocks the page ``path`` was emailed.

    Only counts links that still work. The box uses it to say "Check your
    email" instead of showing the button.

    :param path: Path of the page, for example ``/account/settings/email/``.
    """
    link = _get_unexpired_link()
    if not link:
        return False

    link_path = urlsplit(link["next"]).path
    return link_path == path


def get_reauth_link_next_url():
    """Return the page of the emailed link of this session, or ``None``.

    Used to send the user back to that page when the link didn't work.
    """
    link = session.get(SESSION_REAUTH_LINK_KEY)
    if not link:
        return None
    return link["next"]


def confirm_reauth_link(token):
    """Unlock the pages if ``token`` comes from the link we emailed.

    The link must belong to the current user, be the last one emailed from
    this browser session, and not be expired. It works only once.

    :param token: The ``token`` query argument of the link.
    :returns: The link details (``next`` and ``action``) if it worked,
        otherwise ``None``.
    """
    link = _get_unexpired_link()
    if not link:
        return None

    try:
        data = _link_serializer().loads(token, max_age=_link_ttl_seconds())
    except BadSignature:
        return None

    if data.get("user_id") != _user_id():
        return None
    if not secrets.compare_digest(str(data.get("nonce")), link["nonce"]):
        return None

    # The link may already be gone when it was opened in two tabs at once
    session.pop(SESSION_REAUTH_LINK_KEY, None)
    session[SESSION_REAUTH_AT_KEY] = {"user_id": _user_id(), "at": _now()}
    return link


def make_reauth_send_form(action):
    """Return the form behind the box's button, set to come back to this page.

    :param action: Key in :data:`~invenio_accounts.config.ACCOUNTS_REAUTH_ACTIONS`.
    """
    return ReauthSendForm(
        formdata=None,
        prefix="reauth",
        next=_current_page(),
        action=action,
    )


def get_reauth_box(action):
    """Return what the box at the top of the current page shows.

    Used by the ``reauth_box`` macro. For example::

        {
            "state": "link_sent",
            "email": "jane@example.org",
            "action_text": "change your email address",
            "ttl_minutes": 15,
            "form": ReauthSendForm(...),
        }

    ``state`` is ``"unlocked"`` (the box shows nothing), ``"locked"`` (the box
    shows the button) or ``"link_sent"`` (the box says "Check your email").

    When the page is unlocked, the result is only ``{"state": "unlocked"}``,
    because the box needs nothing else. The other keys are always there for
    ``"locked"`` and ``"link_sent"``.

    :param action: Key in :data:`~invenio_accounts.config.ACCOUNTS_REAUTH_ACTIONS`.
    """
    if not is_reauth_locked():
        return {"state": "unlocked"}

    state = "locked"
    if is_reauth_link_sent_for(request.path):
        state = "link_sent"

    return {
        "state": state,
        "email": current_user.email,
        "action_text": get_reauth_action_text(action),
        "ttl_minutes": get_reauth_link_ttl_minutes(),
        "form": make_reauth_send_form(action),
    }
