# SPDX-FileCopyrightText: 2015-2018 CERN.
# SPDX-FileCopyrightText: 2024 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Invenio user management and authentication."""

from flask import Blueprint, abort, current_app, request
from flask_security.views import anonymous_user_required
from flask_security.views import login as base_login

from ..captcha import challenge_view, is_altcha_enabled
from .security import reauth_confirm, reauth_send, revoke_session, security


@anonymous_user_required
def login(*args, **kwargs):
    """Disable login credential submission if local login is disabled."""
    local_login_enabled = current_app.config.get("ACCOUNTS_LOCAL_LOGIN_ENABLED", True)

    login_form_submitted = request.method == "POST"
    if login_form_submitted and not local_login_enabled:
        # only allow GET requests,
        # avoid credential submission/login via POST
        abort(404)

    return base_login(*args, **kwargs)


def create_settings_blueprint(app):
    """Create settings blueprint."""
    blueprint = Blueprint(
        "invenio_accounts",
        __name__,
        url_prefix="/account/settings",
        template_folder="../templates",
        static_folder="static",
    )

    blueprint.add_url_rule("/login", view_func=login)

    if app.config["ACCOUNTS_SESSION_ACTIVITY_ENABLED"]:
        blueprint.add_url_rule("/security", view_func=security, methods=["GET"])
        blueprint.add_url_rule(
            "/sessions/revoke", view_func=revoke_session, methods=["POST"]
        )

    if is_altcha_enabled(app):
        blueprint.add_url_rule(
            "/altcha/challenge",
            endpoint="altcha_challenge",
            view_func=challenge_view,
            methods=["GET"],
        )

    if app.config.get("ACCOUNTS_REAUTH_ENABLED"):
        blueprint.add_url_rule("/reauth/send", view_func=reauth_send, methods=["POST"])
        blueprint.add_url_rule(
            "/reauth/confirm", view_func=reauth_confirm, methods=["GET"]
        )

    return blueprint
