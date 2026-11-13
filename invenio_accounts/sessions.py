# SPDX-FileCopyrightText: 2015-2026 CERN.
# SPDX-FileCopyrightText: 2024 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Backend session management for accounts.

The actual backend sessions are provided by `flask-kvsession`.
This module provides management functionality and populates the
[`SessionActivity`][invenio_accounts.models.SessionActivity] table as new sessions are
created.
"""

import sys

from flask import after_this_request, current_app, request, session
from invenio_db import db
from invenio_rest.csrf import reset_token
from ua_parser import user_agent_parser
from werkzeug.local import LocalProxy

from .models import SessionActivity
from .proxies import current_accounts

# iptocc>=3 needs Python 3.10.
# Delete this branch when 3.9 is dropped.
if sys.version_info >= (3, 10):
    from iptocc import country_code
else:
    from geolite2 import geolite2

    def country_code(ip):
        """Return the country code, or None, like iptocc>=3."""
        try:
            match = geolite2.reader().get(ip) or {}
        except ValueError:
            return None
        return match.get("country", {}).get("iso_code") if match else None


_sessionstore = LocalProxy(lambda: current_app.kvsession_store)


def _ip2country(ip):
    """Get user country."""
    if ip:
        cc = country_code(ip)
        # "EU" is a registry placeholder, not a country.
        return None if cc == "EU" else cc


def _extract_info_from_useragent(user_agent):
    """Extract extra informations from user."""
    parsed_string = user_agent_parser.Parse(user_agent)
    return {
        "os": parsed_string.get("os", {}).get("family"),
        "browser": parsed_string.get("user_agent", {}).get("family"),
        "browser_version": parsed_string.get("user_agent", {}).get("major"),
        "device": parsed_string.get("device", {}).get("family"),
    }


def add_session(session=None):
    """Add a session to the SessionActivity table.

    Args:
        session: Flask Session object to add. If None, `session`
            is used. The object is expected to have a dictionary entry named
            `"_user_id"` and a field `sid_s`.
    """
    if "_user_id" not in session and "user_id" in session:
        # this is to support both flask-login 0.4.x as well as 0.5+,
        # where 'user_id' was renamed to '_user_id'
        session["_user_id"] = session["user_id"]

    user_id, sid_s = session["_user_id"], session.sid_s
    with db.session.begin_nested():
        session_activity = SessionActivity(
            user_id=user_id,
            sid_s=sid_s,
            ip=request.remote_addr,
            country=_ip2country(request.remote_addr),
            **_extract_info_from_useragent(request.headers.get("User-Agent", "")),
        )
        db.session.merge(session_activity)


def login_listener(app, user):
    """Connect to the user_logged_in signal for table population.

    Args:
        app: The Flask application.
        user: The [`User`][invenio_accounts.models.User] instance.
    """

    @after_this_request
    def add_user_session(response):
        """Regenerate current session and add to the SessionActivity table.

        !!! note

            `flask.session.regenerate()` actually calls Flask-KVSession's
            `flask_kvsession.KVSession.regenerate`.
        """
        # Regenerate the session to avoid session fixation vulnerabilities.
        session.regenerate()
        # Save the session first so that the sid_s gets generated.
        app.session_interface.save_session(app, session, response)
        # Don't add impersonation sessions
        if "_impersonator_id" not in session:
            add_session(session)
            current_accounts.datastore.commit()
        return response


def logout_listener(app, user):
    """Connect to the user_logged_out signal.

    Args:
        app: The Flask application.
        user: The [`User`][invenio_accounts.models.User] instance.
    """

    @after_this_request
    def _commit(response=None):
        if hasattr(session, "sid_s"):
            delete_session(session.sid_s)
        # Regenerate the session to avoid session fixation vulnerabilities.
        session.regenerate()
        current_accounts.datastore.commit()
        return response


def csrf_token_reset(app, user):
    """Connect to the user_logged_in signal to reset the csrf token.

    Args:
        app: The Flask application.
        user: The [`User`][invenio_accounts.models.User] instance.
    """
    reset_token()


def delete_session(sid_s):
    """Delete entries in the data- and kvsessionstore with the given sid_s.

    On a successful deletion, the flask-kvsession store returns 1 while the
    sqlalchemy datastore returns None.

    Args:
        sid_s: The session ID.

    Returns:
        `1` if deletion was successful.
    """
    # Remove entries from sessionstore
    _sessionstore.delete(sid_s)
    # Check if there is an impersonation session
    if request and "_impersonate_id" in session:
        return 0
    # Find and remove the corresponding SessionActivity entry
    db.session.query(SessionActivity).filter_by(sid_s=sid_s).delete()
    return 1


def delete_user_sessions(user):
    """Delete all active user sessions.

    Args:
        user: User instance.

    Returns:
        If `True` then the session is successfully deleted.
    """
    with db.session.begin_nested():
        for s in user.active_sessions:
            _sessionstore.delete(s.sid_s)

        db.session.query(SessionActivity).filter_by(user=user).delete()

    return True


def default_session_store_factory(app):
    """Session store factory.

    If `ACCOUNTS_SESSION_REDIS_URL` is set, it returns a
    `simplekv.memory.redisstore.RedisStore` otherwise
    a `simplekv.memory.DictStore`.
    """
    accounts_session_redis_url = app.config.get("ACCOUNTS_SESSION_REDIS_URL")
    if accounts_session_redis_url:
        import redis
        from simplekv.memory.redisstore import RedisStore

        return RedisStore(redis.StrictRedis.from_url(accounts_session_redis_url))
    from simplekv.memory import DictStore

    return DictStore()
