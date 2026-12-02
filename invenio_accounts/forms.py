# SPDX-FileCopyrightText: 2016-2026 CERN.
# SPDX-License-Identifier: MIT

"""Additional non-userprofile fields used during registration.

Currently supported: ALTCHA
"""

from flask import request
from flask_security.forms import NextFormMixin
from flask_wtf import FlaskForm
from invenio_db import db
from invenio_i18n import gettext as _
from wtforms import HiddenField

from .captcha import AltchaField, has_legacy_recaptcha_config, is_altcha_enabled
from .limiter import (
    enforce_forgot_password_limit,
    enforce_login_limit,
    enforce_send_confirmation_limit,
)
from .proxies import current_datastore
from .utils import validate_domain


def _add_altcha(Form, app, name="register"):
    """Add the ALTCHA field to the form if enabled."""
    if not is_altcha_enabled(app):
        return Form

    class FormWithAltcha(Form):
        altcha = AltchaField()

    if name == "register" and has_legacy_recaptcha_config(app):
        # Deprecated: templates written for reCAPTCHA render ``form.recaptcha``,
        # make it render the ALTCHA widget instead.
        FormWithAltcha.recaptcha = property(lambda self: self.altcha)

    return FormWithAltcha


class RevokeForm(FlaskForm):
    """Form for revoking a session."""

    sid_s = HiddenField()


class ReauthSendForm(FlaskForm):
    """Form behind the button that emails a link to confirm it's the user."""

    next = HiddenField()
    action = HiddenField()


def confirm_register_form_factory(Form, app):
    """Return confirmation for extended registration form."""

    class ConfirmRegisterForm(Form, NextFormMixin):
        def __init__(self, *args, **kwargs):
            """Adds next parameter from URL."""
            super(ConfirmRegisterForm, self).__init__(*args, **kwargs)
            if not self.next.data:
                self.next.data = request.args.get("next", "")

        def validate(self, extra_validators=None):
            """Validate domain on email list."""
            if not super().validate(extra_validators=extra_validators):
                return False

            if not validate_domain(self.email.data):
                self.email.errors.append(_("The email domain is blocked."))
                return False
            return True

    return _add_altcha(ConfirmRegisterForm, app)


def register_form_factory(Form, app):
    """Return extended registration form."""
    return _add_altcha(Form, app)


def login_form_factory(Form, app):
    """Return extended login form."""

    class LoginForm(Form):
        def validate(self, extra_validators=None):
            is_valid = super().validate(extra_validators=extra_validators)
            if app.config.get("ACCOUNTS_LOGIN_RATELIMIT"):
                allowed, message = enforce_login_limit(getattr(self, "user", None))
                if not allowed:
                    self.form_errors = [*self.form_errors, str(message)]
                    self.email.errors = []
                    self.password.errors = []
                    return False
            return is_valid

    return LoginForm


def send_confirmation_form_factory(Form, app):
    """Return extended login form."""

    Form = _add_altcha(Form, app, "send_confirmation")

    class SendConfirmationEmailView(Form):
        """Form which sends confirmation instructions.

        If user not in the system, do not raise but ignore.
        The overriden behaviour exists because the endpoint is public and users can
        take an insight on which emails exist in the system otherwise.
        """

        def validate(self, extra_validators=None):
            # This method does not call ``super().validate()``, so the ALTCHA
            # field has to be validated explicitly.
            altcha = getattr(self, "altcha", None)
            if altcha is not None and not altcha.validate(self):
                return False
            with db.session.no_autoflush:
                self.user = current_datastore.get_user(self.data["email"])
            # Form is valid if user exists and they are not yet confirmed
            if self.user is not None and self.user.confirmed_at is None:
                if app.config.get("ACCOUNTS_SEND_CONFIRMATION_RATELIMIT"):
                    allowed, message = enforce_send_confirmation_limit(self.user)
                    if not allowed:
                        self.email.errors = [*self.email.errors, str(message)]
                        return False
                return True
            return False

    return SendConfirmationEmailView


def forgot_password_form_factory(Form, app):
    """Return forgot-password form with per-account rate limiting and ALTCHA."""
    Form = _add_altcha(Form, app, "forgot_password")

    class ForgotPasswordForm(Form):
        def validate(self, extra_validators=None):
            if not super().validate(extra_validators=extra_validators):
                return False
            allowed, message = enforce_forgot_password_limit(self.user)
            if not allowed:
                self.email.errors = [*self.email.errors, str(message)]
                return False
            return True

    return ForgotPasswordForm
