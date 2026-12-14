<!--
SPDX-FileCopyrightText: 2015-2026 CERN.
SPDX-FileCopyrightText: 2024-2026 Graz University of Technology.
SPDX-FileCopyrightText: 2025 KTH Royal Institute of Technology.
SPDX-FileCopyrightText: 2026 TU Wien.
SPDX-FileCopyrightText: 2026 California Institute of Technology.
SPDX-License-Identifier: MIT
-->

# Changes

## Version v10.1.0 (released 2026-12-14)

- chore(deps): replace maxminddb-geolite2 with iptocc
    * the country of a session's IP address is now looked up with `iptocc`
      instead of the GeoLite2 database bundled by `maxminddb-geolite2`
    * new `ACCOUNTS_GEOIP_DB_PATH` setting to use your own MaxMind DB file
      (`.mmdb`) instead; a file replaced on disk is picked up without a
      restart
- build: bump min required Python to 3.11

## Version v10.0.1 (released 2026-12-07)

- fix(webpack): make altcha bundle theme-independent
    * the ALTCHA bundle was only registered for the `semantic-ui` theme,
      so the assets build failed with `APP_THEME = ["bootstrap3"]`
    * a plain webpack bundle now serves all themes; rebuild the assets
      (`invenio-cli assets build`) after upgrading
    * closes #587
- docs: switch to zensical and md format
    * `README`, `CHANGES` and `CONTRIBUTING` converted to Markdown
    * new `docs` extra; `sphinx` removed from the `tests` extra
- tests: remove unused requests import
- tests: always build the docs, Python 3.9 is no longer tested

## Version v10.0.0 (released 2026-11-24)

**Breaking changes**

- Overridden account templates must render the ALTCHA widget. ALTCHA is
  disabled by default, but once enabled (`ACCOUNTS_ALTCHA_ENABLED = True`,
  or the deprecated reCAPTCHA keys set), forms rendered by overridden
  templates without the widget fail validation. Affected templates:

  - `invenio_accounts/register_user.html`
  - `invenio_accounts/forgot_password.html`
  - `invenio_accounts/send_confirmation.html`
  - `invenio_accounts/base.html` (must define a `javascript` block)

  To update them, render the field with the new `render_altcha` macro and
  load the widget JavaScript, e.g. in `forgot_password.html`:

  ```jinja
  {% from "invenio_accounts/_macros.html" import render_altcha %}

  {{ render_altcha(forgot_password_form) }}

  {%- block javascript %}
    {{ super() }}
    {%- if forgot_password_form.altcha %}
      {{ webpack['invenio-accounts-altcha.js'] }}
    {%- endif %}
  {%- endblock javascript %}
  ```

  Use `send_confirmation_form` in `send_confirmation.html` and `form` in
  `register_user.html`. Then rebuild the assets
  (`invenio-cli assets build`), as a new webpack bundle is added. See the
  default templates for complete examples.

**Deprecations**

- The reCAPTCHA keys `RECAPTCHA_PUBLIC_KEY` and `RECAPTCHA_PRIVATE_KEY`
  are deprecated: when set, ALTCHA is enabled instead and a warning is logged.
  Templates rendering `form.recaptcha` on the register form keep working.
  Use `ACCOUNTS_ALTCHA_ENABLED` instead.

**Changes**

- chore: replace pytz.all_timezones usage by zoneinfo.available_timezones
- feat(registration): replace reCAPTCHA with ALTCHA
    * add ALTCHA, a privacy-friendly proof-of-work captcha, to the register,
      forgot password and send confirmation forms

## Version v9.2.1 (released 2026-10-29)

- fix(profiles): sanitize full name

## Version v9.2.0 (released 2026-09-21)

- test(session): add set-cookie test
- fix(session): only set session permanent if it wasn't permanent before
    * any write operation to the `KVSession` will mark it as modified
    * Flask uses `session.modified` to check if it should add the session
      cookie to the response
    * to avoid setting more session cookies on responses than necessary
      (e.g. because that's bad with HTTP caches), we avoid marking the
      session as modified unnecessarily here

## Version v9.1.0 (released 2026-08-04)

- fix(i18n): include *.mo files in distribution
- cli: don't allow role changes on externally managed
- feat: support unmanaged roles with distinct id and name
- feat: enforce Role id and name are equal

## Version v9.0.1 (released 2026-07-16)

- chore(setup): migrate from setuptools to hatchling
- chore(cleanup): remove outdated and unnecessary file

## Version v9.0.0 (released 2026-06-16)

- chore(setup): bump dependencies
- chore(git-blame): ignore the SPDX license header commit
- chore(licenses): update license headers to use SPDX

## Version v8.1.0 (released 2026-06-05)

- feat: adapt for pluggable password validation

## Version v8.0.0 (released 2026-05-28)

- fix: update password generation and remove passlib dependency
- fix(ui): reorder menu in user settings
- feat(users): add username option to create user
- fix: not adding user_id if configuration prevents it
- fix: better dependencies after communities tests
- fix: conditional dependency to invenio-communities
- fix: Added a comment to the alembic file
- fix: unskipping alembic test
- fix: handle Alembic dependency on invenio-access

## Version v7.2.1 (released 2026-04-17)

- fix: add missing `limits` dependency

## Version v7.2.0 (released 2026-04-13)

- feat(auth): add per-account auth rate limits
    - Enforce per-account limits on forgot-password, login,
      and send-confirmation flows using user-id limiter keys.
    - Add configurable rate-limit and key-prefix settings
      for each protected flow.

## Version v7.1.0 (released 2026-03-12)

- chore: compatibility webargs > 6.0.0
- chore: remove usage of python2 compat

## Version v7.0.0 (released 2026-01-27)

- chore(setup): bump dependencies
- fix: DeprecationWarning: get_user
- fix(chore): DeprecationWarning stdlib
- fix(cli): rollback failed db calls

## Version v6.2.3 (released 2026-01-27)

- chore(black): update formatting to >= 26.0
- chore(setup): pin dependencies

## Version v6.2.2 (released 2025-12-08)

- i18n: pulled translations
- tests: extend support to Python 3.14

## Version v6.2.1 (released 2025-10-20)

- fix(user): allow properties to be accessed via the class
- i18n: pulled translations

## Version v6.2.0 (released 2025-07-17)

- i18n: force pull translations
- docs: update transifex-client installation instructions
- i18n: extract msgs

## Version v6.1.1 (released 2025-07-03)

- fix: find_spec raise ValueError

## Version v6.1.0 (released 2025-07-03)

- fix: pkg_resources DeprecationWarning

## Version v6.0.1 (released 2025-04-28)

- session: fix cleanup session task
- fix: update session removal flash messages for consistent formatting

## Version 6.0.0 (release 2024-12-04)

- fix: cookie_app and users not using same app
- test: fix properties not existing anymore
- tests: fix cookie_jar not existing anymore
- fix: add translation flag for publishing
- tests: apply changes for sqlalchemy>=2.0
- setup: bump major dependencies

## Version v5.1.7 (released 2024-11-29)

- datastore: Fix domain fetching on None value

## Version v5.1.6 (released 2024-11-28)

- setup: pin dependencies

## Version v5.1.5 (released 2024-11-05)

- model: make forward compatible to sqlalchemy >= 2

## Version v5.1.4 (released 2024-11-04)

- UI: fix spacing on password reset form

## Version v5.1.3 (released 2024-10-31)

- UI: fix spacing on password reset form

## Version 5.1.2 (released 2024-09-19)

- setup: bump minimum flask-security-invenio dependency
- security: handle missing value for current session

## Version 5.1.1 (released 2024-08-08)

- revert: commit f9a8a85

## Version 5.1.0 (released 2024-07-30)

- feat(cli): add command for group creation
- feat(cli): add command for domain create

## Version 5.0.1 (released 2024-03-22)

- models: fix username case-insensitive comparator

## Version 5.0.0 (released 2024-03-21)

- fix: before_first_request deprecation
- change module blueprint to callable

## Version 4.0.2 (released 2024-02-19)

- add change history tracking of domains
- add task to calculate domain statistics
- add methods to verify, block and deactivate users in datastore

## Version 4.0.1 (released 2024-02-01)

- models: fix column type for domain status

## Version 4.0.0 (released 2024-01-29)

- sessions: check for request before accessing session
- global: new domain list feature

## Version 3.5.1 (released 2023-12-10)

- views: disable registering of `settings.change_password` menu
  if `ACCOUNTS_REGISTER_BLUEPRINT` is False

## Version 3.5.0 (released 2023-11-10)

- datastore: override put method to add changes to db history

## Version 3.4.4 (released 2023-11-10)

models: do not set value in user preference getter

## Version 3.4.3 (released 2023-10-20)

- email: force lowercase

## Version 3.4.2 (released 2023-10-17)

- Adds support for user impersonation

## Version 3.4.1 (released 2023-10-14)

- datastore: prevent autoflush on db

## Version 3.4.0 (released 2023-08-30)

- templates: refactor send confirmation template

## Version 3.3.1 (released 2023-08-23)

- config: set `ACCOUNTS_DEFAULT_USERS_VERIFIED` to False by default

## Version 3.3.0 (released 2023-08-21)

- models: add `verified_at` column in User model. The default value is controlled by
  a new config variable called `ACCOUNTS_DEFAULT_USERS_VERIFIED`. If True, then a date
  is generated, otherwise is set to `None`.

## Version 3.2.1 (released 2023-08-17)

- alembic: fix sqlalchemy op.execute statements due to latest sqlalchamy-continuum

## Version 3.2.0 (released 2023-08-02)

- users: add blocket_at and verified_at data model fields

## Version 3.1.0 (released 2023-07-31)

- templates: Improve accessibility and layout
- pulled translations

## Version 3.0.3 (released 2023-06-15)

- models: fix autogeneration of role id

## Version 3.0.2 (released 2023-06-14)

- alembic: adapt recipe to mysql

## Version 3.0.1 (released 2023-06-14)

- alembic: fix upgrade recipes

## Version 3.0.0 (released 2023-06-14)

- models: add managed field to groups
- models: alter primary key type of group (id)
- cli: pass id on create role action

## Version 2.2.0 (released 2023-04-25)

- models: add support for locale in user preferences

## Version 2.1.0 (released 2023-03-01)

- global: replace deprecated babelex imports
- update invenio-i18n

## Version 2.0.2 (released 2022-12-14)

- cli: add `--confirm` flag when creating a user
- new config variables to set the default user and email visibility
- register_user: method accepts new argument, `send_register_msg`, to control
  programmatically the send of registration email independently of the global
  configuration.

## Version 2.0.1 (released 2022-11-18)

- Add translation workflow
- Add pulled translations
- Add black
- Fix icons not appearing

## Version 2.0.0 (released 2022-05-23)

- Adds customizable user profiles and user preferences fields to the user
  data model.

- Adds version counter to the user table to enable optimistic concurrency
  control on the user table.

- Moves login information fields from user table to a separate login
  information table.

- Moves the external user identity table from Invenio-OAuthclient to
  Invenio-Accounts.

- Adds support for tracking changed users within a transaction to allow for
  updating the related indexes.

- Changes from using Flask-Security to using a private fork named
  Flask-Security-Invenio. Flask-Security-Too was evaluated but was found to
  have significantly increased scope with features not needed.

## Version 1.4.9 (released 2021-12-04)

- Fixed issue with account creation via CLI due to issue with changed API in
  Flask-WTF.

## Version 1.4.8 (released 2021-10-18)

- Unpin Flask requirement.

## Version 1.4.7 (released 2021-10-06)

- Adds celery task to remove IP addresses from user table after a specified
  retention period (defaults to 30 days).

## Version 1.4.6 (released 2021-07-12)

- Adds german translations

## Version 1.4.5 (released 2021-05-21)

- Removes config entrypoint.
- Bump module versions.

## Version 1.4.4 (released 2021-05-11)

- Enables login view function overridability.
- Allows to disable local login via configuration variable.

## Version 1.4.3 (released 2020-12-17)

- Adds theme dependent icons.

## Version 1.4.2 (released 2020-12-11)

- Fixes logout from security view.

## Version 1.4.1 (released 2020-12-10)

- Fixes styling of forgot password form in semantic ui theme.

## Version 1.4.0 (released 2020-12-09)

- Major: adds new Semantic UI theme.
- Adds Turkish translations.
- Fixes `next` parameter being used in the sign-up form.
- Fixes issue with translation files causing translations not to be picked up.
- Fixes wording from sign in to log in.
- Removes password length validation during login.

## Version 1.3.0 (released 2020-05-15)

- Refreshes the CSRF token on login and logout.
- Removes the example app.
- Migrate from `Flask-KVSession` to `Flask-KVSession-Invenio`, fork of
  the former.

## Version 1.2.2 (released 2020-05-13)

*This release was removed from PyPI on 2020-05-15 due to issues with the
release.*

## Version 1.2.1 (released 2020-04-28)

- Fixes issue with the latest WTForms v2.3.x release which now requires an
  extra library for email validation.

## Version 1.2.0 (released 2020-03-09)

- Replaces Flask dependency with centrally managed invenio-base

## Version 1.1.4 (released 2020-04-28)

- Fixes issue with the latest WTForms v2.3.x release which now requires an
  extra library for email validation.

## Version 1.1.3 (released 2020-02-19)

- Replaces Flask-CeleryExt to invenio-celery due to version incompatibilities
  with celery, kombu. Removes Flask-BabelExt already provided by invenio-i18n

## Version 1.1.2 (released 2020-02-12)

- Fixes requirements for Flask, Werkzeug and Flask-Login due to
  incompatibilities of latest released modules.

## Version 1.1.1 (released 2019-03-10)

- Fixes an issue where the HTTP headers X-Session-ID and X-User-ID are added
  even if the value is not known. This causes 'None' to be logged in Nginx,
  instead of simply '-'.

## Version 1.1.0 (released 2019-02-15)

- Added support for for adding the user id and session id of the current user
  into the HTTP headers (`X-User-ID` and `X-Session-ID`) for upstream
  servers to use. For instance, this way current user/session ids can be logged
  by Nginx into the web server access logs. The feature is off by default and
  can be enabled via the `ACCOUNTS_USERINFO_HEADERS` configuration variable.
  Note: The upstream server should strip the two headers from the response
  returned to the client. The purpose is purely to allow upstream proxies like
  Nginx to log the user/session id for a specific request.

- Changed token expiration from 5 days to 30 minutes for the password reset
  token and email confirmation token. Using the tokens will as a side-effect
  login in the user, which means that if the link is leaked (e.g. forwarded by
  the users themselves), then another person can use the link to access the
  account. Flask-Security v3.1.0 addresses this issue, but has not yet been
  released.

- Fixes issue that could rehash the user password in the adminstration
  interface.

## Version 1.0.2 (released 2018-10-31)

- Added AnonymousIdentity loader to app initialisation to fix the `any_user`
  Need in Invenio-Access.

## Version 1.0.1 (released 2018-05-25)

- Bumped Flask-CeleryExt from v0.3.0 to v0.3.1 to fix issue with Celery version
  string not being parsable and thus causing problems with installing Celery.

## Version 1.0.0 (released 2018-03-23)

- Initial public release.
