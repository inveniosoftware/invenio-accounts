# SPDX-FileCopyrightText: 2022 TU Wien.
# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Schemas for user profiles and preferences."""

import zoneinfo

from flask import current_app
from invenio_i18n import lazy_gettext as _
from marshmallow import Schema, ValidationError, fields, post_load


def validate_visibility(value):
    """Check if the value is a valid visibility setting."""
    if value not in ["public", "restricted"]:
        raise ValidationError(
            message=str(_("Value must be either 'public' or 'restricted'."))
        )


def validate_locale(value):
    """Check if the value is a valid locale."""
    locales = current_app.extensions["invenio-i18n"].get_locales()
    locales = [locale.language for locale in locales]

    if value not in locales:
        raise ValidationError(message=str(_("Value must be a valid locale.")))
    current_app.config["BABEL_DEFAULT_LOCALE"] = value


def validate_timezone(value):
    """Check if the value is a valid timezone."""
    if value not in zoneinfo.available_timezones():
        raise ValidationError(message=str(_("Value must be a valid timezone.")))
    current_app.config["BABEL_DEFAULT_TIMEZONE"] = value


class UserProfileSchema(Schema):
    """The default user profile schema."""

    full_name = fields.String()
    affiliations = fields.String()


class UserPreferencesSchema(Schema):
    """The default schema for user preferences."""

    visibility = fields.String(validate=validate_visibility)
    email_visibility = fields.String(validate=validate_visibility)
    locale = fields.String(validate=validate_locale)
    timezone = fields.String(validate=validate_timezone)
    accept_ownership_transfers = fields.Boolean(load_default=False)

    @post_load
    def coerce_ownership_transfer_visibility(self, data, **kwargs):
        """Force the transfer toggle off unless the profile is public.

        A missing ``visibility`` counts as ``"restricted"``, matching
        ``UserPreferenceDict`` and the transfer eligibility checks. Hiding
        the profile auto-disables the toggle (even in the same save), and it
        cannot be enabled while hidden. Coercion runs in ``post_load`` so it
        works on marshmallow's result, not the caller's input dict.
        """
        if data.get("visibility", "restricted") == "restricted":
            data["accept_ownership_transfers"] = False
        return data

