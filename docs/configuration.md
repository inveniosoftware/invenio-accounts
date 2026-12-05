<!--
SPDX-FileCopyrightText: 2015-2018 CERN.
SPDX-FileCopyrightText: 2026 California Institute of Technology.
SPDX-License-Identifier: MIT
-->

# Configuration

Invenio-Accounts depends on many existing community packages, so a large part
of the configuration is defined by these packages.

Please refer to the documentation of each package for a full overview over
which configration variables that are available:

- [Flask-Security](https://flask-security.readthedocs.io)
- [Flask-Login](https://flask-login.readthedocs.io/)
- [Flask-Principal](https://pythonhosted.org/Flask-Principal/)
- [Flask-KVSession](http://pythonhosted.org/Flask-KVSession/)

Below we only cover the most important configuration options for
Invenio-Accounts.

## Secret key

The `SECRET_KEY` (see
[Flask](https://flask.palletsprojects.com/en/stable/config/#builtin-configuration-values)
documentation) is the most important configuration variable. A large part of
the security of a web application is based on the secrecy of the value. In case
the secret key is leaked, it is imperative that a new secret key is created.

## Sessions

Server-side session data can be saved in different data stores (e.g. Redis),
you must therefore provide a factory that returns the KV session store object:

::: invenio_accounts.config.ACCOUNTS_SESSION_STORE_FACTORY

::: invenio_accounts.config.ACCOUNTS_SESSION_REDIS_URL

## Password hashing

Invenio defaults to use PBKDF2 SHA512 algorithm for password hashing:

::: invenio_accounts.config.SECURITY_PASSWORD_HASH

Invenio has support for storing hashes using many different algoritms. For
instance, by default Invenio also supports Invenio v1.x password hashes to make
migration from v1.x easier. Legacy v1.x password hashes will however be
automatically migrated to the new stronger algorithm the next time a user
login. You can control the supported and deprecated algorithms using the
following two configuration variables:

::: invenio_accounts.config.SECURITY_PASSWORD_SCHEMES

::: invenio_accounts.config.SECURITY_DEPRECATED_PASSWORD_SCHEMES

## Captcha

The user registration form can be protected by [ALTCHA](https://altcha.org),
a privacy-friendly proof-of-work captcha. Challenges are issued and verified by
the application itself, without any third-party service.

::: invenio_accounts.config.ACCOUNTS_ALTCHA_ENABLED

::: invenio_accounts.config.ACCOUNTS_ALTCHA_HMAC_KEY

::: invenio_accounts.config.ACCOUNTS_ALTCHA_ALGORITHM

::: invenio_accounts.config.ACCOUNTS_ALTCHA_COST

::: invenio_accounts.config.ACCOUNTS_ALTCHA_EXPIRES

### reCAPTCHA (deprecated)

Google [reCAPTCHA](https://www.google.com/recaptcha/) has been replaced by
ALTCHA. For backward compatibility, setting both reCAPTCHA keys enables ALTCHA
(and `form.recaptcha` renders the ALTCHA widget in custom templates), and a
deprecation warning is emitted at start-up. These keys will be removed in a
future release:

- `RECAPTCHA_PUBLIC_KEY`: the reCAPTCHA site key. Defaults to `None`.
- `RECAPTCHA_PRIVATE_KEY`: the reCAPTCHA secret key. Defaults to `None`.

## User tracking

Invenio-Accounts by default comes with user tracking enabled. The user tracking
can be disabled using the configuration variables:

::: invenio_accounts.config.ACCOUNTS_SESSION_ACTIVITY_ENABLED

::: invenio_accounts.config.SECURITY_TRACKABLE

When a user login the following information is tracked:

- IP address (current and previous)
- Timestamp (current and previous)
- Login count

A user **do not** have control over above information as it is logged for
security purposes.

In addition Invenio is tracking all active sessions of a user. For each active
session we track:

- IP address
- Country of IP address
- Browser (e.g. Chrome)
- Browser version
- Operating system (e.g. MacOS)
- Device type (e.g. iPhone).

The user **do** have full control over the active sessions, meaning they can
browse and revoke active session resulting in that the information is removed.
The session activity tracking feature is used to allow users to logout from all
their active sessions, but also allow administrators to ban a user and ensure
they are logged out of all active sessions in the application.

### Cleaning session activity table

If the session activity tracking is enabled you should also ensure that you
regularly clean the session tracking tables for expired sessions. You do this
by configuring a Celery Beat schedule similar to this:

```python
from datetime import timedelta

CELERYBEAT_SCHEDULE = {
    'session_cleaner': {
        'task': 'invenio_accounts.tasks.clean_session_table',
        'schedule': timedelta(days=1),
    },
    'delete_login_ips': {
        'task': 'invenio_accounts.tasks.delete_ips',
        'schedule': timedelta(days=30),
    }
}
```

## Templates

You can customize many of the templates used to render user registration,
login, logout, email confirmations etc. Here are some few of the possiblities:

::: invenio_accounts.config.SECURITY_LOGIN_USER_TEMPLATE

::: invenio_accounts.config.SECURITY_REGISTER_USER_TEMPLATE

::: invenio_accounts.config.SECURITY_RESET_PASSWORD_TEMPLATE

::: invenio_accounts.config.SECURITY_CHANGE_PASSWORD_TEMPLATE

::: invenio_accounts.config.SECURITY_FORGOT_PASSWORD_TEMPLATE

::: invenio_accounts.config.SECURITY_SEND_CONFIRMATION_TEMPLATE

::: invenio_accounts.config.SECURITY_SEND_LOGIN_TEMPLATE

## URLs

You can also customize the URLs under which you register and login in case you
e.g. do not like the current naming:

::: invenio_accounts.config.SECURITY_LOGIN_URL

::: invenio_accounts.config.SECURITY_LOGOUT_URL

::: invenio_accounts.config.SECURITY_REGISTER_URL

::: invenio_accounts.config.SECURITY_RESET_URL

## Feature flags

A lot of the behaviour of Invenio-Accounts can be enabled/disabled depending on
your current needs. Here are some of the feature flag options:

::: invenio_accounts.config.SECURITY_REGISTERABLE

::: invenio_accounts.config.SECURITY_RECOVERABLE

::: invenio_accounts.config.SECURITY_CONFIRMABLE

::: invenio_accounts.config.SECURITY_CHANGEABLE

::: invenio_accounts.config.SECURITY_LOGIN_WITHOUT_CONFIRMATION
