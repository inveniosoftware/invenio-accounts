# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
# SPDX-License-Identifier: MIT

"""Forgot-password rate limit helpers."""

from flask import current_app
from limits import parse_many


def _enforce_user_limit(user, limit_key, key_prefix_key, message_key):
    limit_value = current_app.config.get(limit_key)
    if not limit_value:
        return True, None

    limiter_ext = current_app.extensions["invenio-app"].limiter
    if not current_app.config.get("RATELIMIT_ENABLED", True):
        return True, None

    key_prefix = current_app.config[key_prefix_key]

    user_id = getattr(user, "id", None)
    if user_id is None:
        return True, None

    key = str(user_id)

    for item in parse_many(limit_value):
        allowed = limiter_ext.limiter.hit(item, key_prefix, key)
        if not allowed:
            return False, current_app.config[message_key]
    return True, None


def enforce_forgot_password_limit(user):
    """Return result for forgot-password per-account rate limit."""
    return _enforce_user_limit(
        user=user,
        limit_key="ACCOUNTS_FORGOT_PASSWORD_EMAIL_RATELIMIT",
        key_prefix_key="ACCOUNTS_FORGOT_PASSWORD_EMAIL_RATELIMIT_KEY_PREFIX",
        message_key="ACCOUNTS_FORGOT_PASSWORD_EMAIL_RATELIMIT_MSG",
    )


def enforce_login_limit(user):
    """Return result for login per-account rate limit."""
    return _enforce_user_limit(
        user=user,
        limit_key="ACCOUNTS_LOGIN_RATELIMIT",
        key_prefix_key="ACCOUNTS_LOGIN_RATELIMIT_KEY_PREFIX",
        message_key="ACCOUNTS_LOGIN_RATELIMIT_MSG",
    )


def enforce_reauth_send_limit(user):
    """Return result for the confirmation-link per-account rate limit.

    The limit is set by default, so it is skipped without Invenio-App's limiter.
    """
    if "invenio-app" not in current_app.extensions:
        current_app.logger.warning(
            "The confirmation-link rate limit (ACCOUNTS_REAUTH_SEND_RATELIMIT) "
            "is not applied because Invenio-App is not installed."
        )
        return True, None
    return _enforce_user_limit(
        user=user,
        limit_key="ACCOUNTS_REAUTH_SEND_RATELIMIT",
        key_prefix_key="ACCOUNTS_REAUTH_SEND_RATELIMIT_KEY_PREFIX",
        message_key="ACCOUNTS_REAUTH_SEND_RATELIMIT_MSG",
    )


def enforce_send_confirmation_limit(user):
    """Return result for send-confirmation per-account rate limit."""
    return _enforce_user_limit(
        user=user,
        limit_key="ACCOUNTS_SEND_CONFIRMATION_RATELIMIT",
        key_prefix_key="ACCOUNTS_SEND_CONFIRMATION_RATELIMIT_KEY_PREFIX",
        message_key="ACCOUNTS_SEND_CONFIRMATION_RATELIMIT_MSG",
    )
