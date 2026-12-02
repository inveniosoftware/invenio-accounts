# SPDX-FileCopyrightText: 2016-2026 CERN.
# SPDX-FileCopyrightText: 2021 TU Wien.
# SPDX-FileCopyrightText: 2022-2024 KTH Royal Institute of Technology
# SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
# SPDX-License-Identifier: MIT

"""Default configuration for ACCOUNTS."""

from datetime import timedelta

from invenio_i18n import gettext as _t
from invenio_i18n import lazy_gettext as _

from .profiles import UserPreferencesSchema, UserProfileSchema
from .views import login

ACCOUNTS = True
"""Tells if the templates should use the accounts module.

If False, you won't be able to login via the web UI.
"""

ACCOUNTS_RETENTION_PERIOD = timedelta(days=30)

ACCOUNTS_SESSION_STORE_FACTORY = (
    "invenio_accounts.sessions:default_session_store_factory"
)
"""Import path or function of factory used to generate the session store
object.

When  ``ACCOUNTS_SESSION_REDIS_URL`` will use redis as cache system otherwise
otherwise it will use the in-memory backend :class:`simplekv.memory.DictStore`.
"""

ACCOUNTS_SESSION_REDIS_URL = None
"""Redis URL used by the module as a cache system for sessions."""

ACCOUNTS_REGISTER_BLUEPRINT = None
"""Register the Security blueprint or not.

It can be used to override the ``register_blueprint`` option.

.. note:: If the value is ``None``, then the blueprint is not registered.
"""

ACCOUNTS_USE_CELERY = None
"""Tells if the module should use Celery or not.

By default, it uses Celery if it can find it.
"""

ACCOUNTS_SESSION_ACTIVITY_ENABLED = True
"""Enable session activity tracking."""

ACCOUNTS_SETTINGS_SECURITY_TEMPLATE = "invenio_accounts/settings/security.html"
"""Template for the account security page."""

ACCOUNTS_CONFIRM_EMAIL_ENDPOINT = None
"""Value to be used for the confirmation email link in the UI application."""

ACCOUNTS_DEFAULT_EMAIL_VISIBILITY = "restricted"
"""Default Email visibility value can be set to either 'restricted' or 'public'."""

ACCOUNTS_REST_CONFIRM_EMAIL_ENDPOINT = "/confirm/{token}"
"""Value to be used for the confirmation email link in the API application.

Can be a Flask endpoint (e.g. "invenio_accounts_rest_auth.confirm_email"), or
a URL part (e.g. "https://ui.example.com/confirm-email", "/confirm-email").

This will be used to build an absolute URL, thus if e.g. a hostname isn't
included, the one from the current request's context will be used.
"""

ACCOUNTS_RESET_PASSWORD_ENDPOINT = None
"""Value to be used for the confirmation email link in the UI application."""

ACCOUNTS_REST_RESET_PASSWORD_ENDPOINT = "/lost-password/{token}"
"""Value to be used for the reset password link in the API application.

Can be a Flask endpoint (e.g. "invenio_accounts_rest_auth.reset_password"), or
a URL part (e.g. "https://ui.example.com/reset-password", "/reset-password").

This will be used to build an absolute URL, thus if e.g. a hostname isn't
included, the one from the current request's context will be used.
"""

ACCOUNTS_FORGOT_PASSWORD_EMAIL_RATELIMIT = None
"""Flask-Limiter rate limit string for forgot-password requests per account.

Example: ``"3 per hour"``. Disabled when ``None``.
"""

ACCOUNTS_FORGOT_PASSWORD_EMAIL_RATELIMIT_KEY_PREFIX = "accounts.fp_email"
"""Prefix used to namespace forgot-password per-account limiter keys."""

ACCOUNTS_FORGOT_PASSWORD_EMAIL_RATELIMIT_MSG = _(
    "Too many password-reset requests for this account. Please try again later."
)
"""Message shown when forgot-password per-account rate limit is exceeded."""

ACCOUNTS_LOGIN_RATELIMIT = None
"""Flask-Limiter rate limit string for login requests per account.

Example: ``"5 per 15 minutes"``. Disabled when ``None``.
"""

ACCOUNTS_LOGIN_RATELIMIT_KEY_PREFIX = "accounts.login"
"""Prefix used to namespace login per-account limiter keys."""

ACCOUNTS_LOGIN_RATELIMIT_MSG = _(
    "Too many login attempts for this account. Please try again later."
)
"""Message shown when login per-account rate limit is exceeded."""

ACCOUNTS_SEND_CONFIRMATION_RATELIMIT = None
"""Flask-Limiter rate limit string for send-confirmation requests per account.

Example: ``"3 per hour"``. Disabled when ``None``.
"""

ACCOUNTS_SEND_CONFIRMATION_RATELIMIT_KEY_PREFIX = "accounts.cf_email"
"""Prefix used to namespace send-confirmation per-account limiter keys."""

ACCOUNTS_SEND_CONFIRMATION_RATELIMIT_MSG = _(
    "Too many confirmation-email requests for this account. Please try again later."
)
"""Message shown when send-confirmation per-account rate limit is exceeded."""

ACCOUNTS_REAUTH_ENABLED = True
"""Ask users to confirm it's them by email before sensitive account changes.

Pages such as Email, Change password, Linked accounts and Applications stay
locked until the user opens a link we email them. Set it to ``False`` to turn
this off: the pages then always behave as unlocked.
"""

ACCOUNTS_REAUTH_WINDOW = timedelta(minutes=10)
"""How long the pages stay unlocked after the user opens the link."""

ACCOUNTS_REAUTH_LINK_TTL = timedelta(minutes=15)
"""How long the emailed link works."""

ACCOUNTS_REAUTH_EMAIL_SUBJECT = _("Confirm it's you")
"""Subject of the email with the link."""

ACCOUNTS_REAUTH_ACTIONS = {
    "email": _("change your email address"),
    "password": _("change your password"),
    "linked_accounts": _("manage your linked accounts"),
    "applications": _("manage your applications and tokens"),
    "authorize_application": _("give an application access to your account"),
    "vcs": _("manage your connected repositories"),
}
"""What the user is doing on each locked page, as shown in the email.

The email says "Someone, hopefully you, wants to <text>". The keys are the
names that pages pass to the ``reauth_box`` macro. A page with a key that is
not here gets a general text.
"""

ACCOUNTS_REAUTH_SEND_RATELIMIT = "3 per 10 minutes; 10 per day"
"""Flask-Limiter rate limit string for sending confirmation links per account.

Applied when Invenio-App's rate limiter is available. Disabled when ``None``.
"""

ACCOUNTS_REAUTH_SEND_RATELIMIT_KEY_PREFIX = "accounts.reauth"
"""Prefix used to namespace confirmation-link per-account limiter keys."""

ACCOUNTS_REAUTH_SEND_RATELIMIT_MSG = _(
    "Too many confirmation links requested for this account. Please try again later."
)
"""Message shown when the confirmation-link per-account rate limit is exceeded."""

ACCOUNTS_REST_AUTH_VIEWS = {
    "login": "invenio_accounts.views.rest:LoginView",
    "logout": "invenio_accounts.views.rest:LogoutView",
    "user_info": "invenio_accounts.views.rest:UserInfoView",
    "register": "invenio_accounts.views.rest:RegisterView",
    "forgot_password": "invenio_accounts.views.rest:ForgotPasswordView",
    "reset_password": "invenio_accounts.views.rest:ResetPasswordView",
    "change_password": "invenio_accounts.views.rest:ChangePasswordView",
    "send_confirmation": "invenio_accounts.views.rest:SendConfirmationEmailView",
    "confirm_email": "invenio_accounts.views.rest:ConfirmEmailView",
    "sessions_list": "invenio_accounts.views.rest:SessionsListView",
    "sessions_item": "invenio_accounts.views.rest:SessionsItemView",
}
"""List of REST API authentication views."""

# Change Flask-Security defaults
SECURITY_PASSWORD_HASH = "pbkdf2_sha512"
"""Default password hashing algorithm for new passwords."""

SECURITY_PASSWORD_SCHEMES = ["pbkdf2_sha512", "invenio_aes_encrypted_email"]
"""Supported password hashing algorithms (for passwords already stored).

You should include both the default, supported and any deprecated schemes.
"""

SECURITY_DEPRECATED_PASSWORD_SCHEMES = ["invenio_aes_encrypted_email"]
"""Deprecated password hashing algorithms.

Password hashes in a deprecated scheme are automatically migrated to the
new default algorithm the next time the user login.
"""

SECURITY_PASSWORD_SINGLE_HASH = ["invenio_aes_encrypted_email"]
"""Password hashing algorithms requiring single hasing only."""

SECURITY_DEFAULT_REMEMBER_ME = False
""""Remember me" default value in login form.

This is only the default value in the login form. A user can always choose to
change it when they login.
"""

SECURITY_CHANGEABLE = True
"""Allow password change by users."""

SECURITY_CONFIRMABLE = True
"""Allow user to confirm their email address."""

SECURITY_RECOVERABLE = True
"""Allow password recovery by users."""

SECURITY_REGISTERABLE = True
"""Allow users to register."""

SECURITY_CONFIRM_EMAIL_WITHIN = "30 minutes"
"""Amount of time the email confirmation link is active.

Note, since the confirmation link will also login the associated user we expire
the link fast.
"""

SECURITY_RESET_PASSWORD_WITHIN = "30 minutes"
"""Amount of time the password reset link is active.

Note, since the confirmation link will also login the associated user we expire
the link fast.
"""

SECURITY_TRACKABLE = True
"""Enable user tracking on login."""

SECURITY_LOGIN_WITHOUT_CONFIRMATION = True
"""Allow users to login without first confirming their email address."""

SECURITY_PASSWORD_SALT = None
"""Salt for storing passwords."""

# Change default templates
SECURITY_FORGOT_PASSWORD_TEMPLATE = "invenio_accounts/forgot_password.html"
"""Default template for password recovery (asking for email)."""

SECURITY_LOGIN_USER_TEMPLATE = "invenio_accounts/login_user.html"
"""Default template for login."""

SECURITY_REGISTER_USER_TEMPLATE = "invenio_accounts/register_user.html"
"""Default template for user registration."""

SECURITY_RESET_PASSWORD_TEMPLATE = "invenio_accounts/reset_password.html"
"""Default template for password recovery (reset of the password)."""

SECURITY_CHANGE_PASSWORD_TEMPLATE = "invenio_accounts/change_password.html"
"""Default template for change password."""

SECURITY_SEND_CONFIRMATION_TEMPLATE = "invenio_accounts/send_confirmation.html"
"""Default template for email confirmation."""

SECURITY_SEND_LOGIN_TEMPLATE = "invenio_accounts/send_login.html"
"""Default template for email confirmation."""

SECURITY_REGISTER_URL = "/signup/"
"""URL endpoint for user registation."""

SECURITY_RESET_URL = "/lost-password/"
"""URL endpoint for password recovery."""

SECURITY_LOGIN_URL = "/login/"
"""URL endpoint for login."""

SECURITY_LOGOUT_URL = "/logout/"
"""URL endpoint for logout."""

SECURITY_CHANGE_URL = "/account/settings/password/"
"""URL endpoint for password change."""

SECURITY_MSG_LOCAL_LOGIN_DISABLED = (_t("Local login is disabled."), "error")
"""The error to be displayed in REST login when local login is disabled."""

SECURITY_MSG_REGISTRATION_DISABLED = (_t("Registration is disabled."), "error")
"""The error to be displayed in REST registration when it is disabled."""

SECURITY_MSG_PASSWORD_CHANGE_DISABLED = (_t("Password change is disabled."), "error")
"""The error to be displayed in REST password change when it is disabled."""

SECURITY_MSG_PASSWORD_RECOVERY_DISABLED = (
    _t("Password recovery is disabled."),
    "error",
)
"""The error to be displayed in REST password recovery when it is disabled."""

SECURITY_MSG_PASSWORD_RESET_DISABLED = (_t("Password reset is disabled."), "error")
"""The error to be displayed in REST password reset when it is disabled."""

REMEMBER_COOKIE_DURATION = timedelta(days=90)
"""Remember me cookie life time changed to 90 days instead of 365 days."""

# JWT related config
ACCOUNTS_JWT_ENABLE = True
"""Enable JWT support.

.. note::

    More details about `JWT <https://jwt.io>`_
"""

ACCOUNTS_JWT_DOM_TOKEN = True
"""Register JWT context processor.

.. code-block:: html

    {% if current_user.is_authenticated %}
        {{ jwt() }}
    {% endif %}

This will generate a ``hidden`` field as follows:

.. code-block:: html

    <input type="hidden" name="authorized_token" value="xxx">

On your API call you can use it with simple javascript, an example using
``jQuery`` is the following:

.. code-block:: javascript

    $.ajax({
        url: '/example',
        method: 'POST',
        beforeSend: function(request) {
            request.setRequestHeader(
                'Authorization',
                'Bearer ' + $('[name=authorized_token]').val()
            );
        },
    });
"""

ACCOUNTS_JWT_DOM_TOKEN_TEMPLATE = "invenio_accounts/jwt.html"
"""Template for the context processor."""

ACCOUNTS_JWT_SECRET_KEY = None
"""Secret key for JWT.

.. note::

    If is set to ``None`` it will use the ``SECRET_KEY``.
"""

ACCOUNTS_JWT_EXPIRATION_DELTA = timedelta(days=1)
"""Token expiration period for JWT."""

ACCOUNTS_JWT_ALOGORITHM = "HS256"
"""Set JWT encryption alogirthm.

.. note::

   `Available aglorithms
   <https://pyjwt.readthedocs.io/en/latest/algorithms.html>`_
"""

ACCOUNTS_JWT_DECODE_FACTORY = "invenio_accounts.utils:jwt_decode_token"
"""Import path of factory used to decode JWT."""

ACCOUNTS_JWT_CREATION_FACTORY = "invenio_accounts.utils:jwt_create_token"
"""Import path of factory used to generate JWT."""

ACCOUNTS_ALTCHA_ENABLED = False
"""Enable the ALTCHA proof-of-work captcha."""

ACCOUNTS_ALTCHA_WIDGET_ATTRS = {"display": "floating", "auto": "onsubmit"}
"""Default HTML attributes of the ``<altcha-widget>`` element."""

ACCOUNTS_ALTCHA_HMAC_KEY = None
"""Secret used to sign ALTCHA challenges.

.. note::

    If set to ``None``, a key derived from ``SECRET_KEY`` is used.
"""

ACCOUNTS_ALTCHA_ALGORITHM = "PBKDF2/SHA-256"
"""Key derivation algorithm used for ALTCHA challenges."""

ACCOUNTS_ALTCHA_COST = 5000
"""Cost (e.g. number of iterations) of the ALTCHA key derivation algorithm."""

ACCOUNTS_ALTCHA_EXPIRES = timedelta(minutes=10)
"""Validity period of an ALTCHA challenge.

A solved challenge can only be used once within this period. Replay protection
relies on the rate limiter storage of Invenio-App (``RATELIMIT_STORAGE_URI``).
With ``RATELIMIT_ENABLED = False``, there is no such storage and a solved
challenge can be reused until it expires.
"""

ACCOUNTS_USERINFO_HEADERS = False
"""If True, add X-Session-ID and X-User-ID to the HTTP response."""

ACCOUNTS_LOGIN_VIEW_FUNCTION = login
"""The view function to use for the login endpoint.

This can be either an import string, or the view function itself.
If set to None, the default login view function from Flask-Security will be
left as is.
"""

ACCOUNTS_LOCAL_LOGIN_ENABLED = True
"""Whether or not login with local account credentials should be enabled."""

ACCOUNTS_USER_PREFERENCES_SCHEMA = UserPreferencesSchema()
"""The schema to use for validation of the user preferences."""

ACCOUNTS_USER_PROFILE_SCHEMA = UserProfileSchema()
"""The schema to use for validation of the user profile."""

ACCOUNTS_DEFAULT_USER_VISIBILITY = "restricted"
"""Default User visibility value can be set to either 'restricted' or 'public'."""

ACCOUNTS_USERNAME_REGEX = r"^[a-zA-Z][a-zA-Z0-9-_]{2,255}$"
"""The regular expression used for validating usernames.

.. note:: When this configuration value is overridden, the value for
          ``ACCOUNTS_USERNAME_RULES_TEXT`` should be updated as well,
          to reflect the changes.
"""

ACCOUNTS_USERNAME_RULES_TEXT = _(
    "Username must start with a letter, be at least three characters long and"
    " only contain alphanumeric characters, dashes and underscores."
)
"""Description of username validation rules.

.. note:: Used for both form help text and for form validation error.
"""

ACCOUNTS_DEFAULT_USERS_VERIFIED = False
"""Default verified status: if set to 'True', users are verified by default."""
