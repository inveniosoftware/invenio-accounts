..
    SPDX-FileCopyrightText: 2015-2026 CERN.
    SPDX-License-Identifier: MIT

Configuration
=============
Invenio-Accounts depends on many existing community packages, so a large part
of the configuration is defined by these packages.

Please refer to the documentation of each package for a full overview over
which configration variables that are available:

- `Flask-Security <https://flask-security.readthedocs.io>`_
- `Flask-Login <https://flask-login.readthedocs.io/>`_
- `Flask-Principal <https://pythonhosted.org/Flask-Principal/>`_
- `Flask-KVSession <http://pythonhosted.org/Flask-KVSession/>`_

Below we only cover the most important configuration options for
Invenio-Accounts.

Secret key
----------
The ``SECRET_KEY`` (see `Flask
<http://flask.pocoo.org/docs/0.12/config/#builtin-configuration-values>`_
documentation) is the most important configuration variable. A large part of
the security of a web application is based on the secrecy of the value. In case
the secret key is leaked, it is imperative that a new secret key is created.

Sessions
--------
Server-side session data can be saved in different data stores (e.g. Redis),
you must therefore provide a factory that returns the KV session store object:

.. autodata:: invenio_accounts.config.ACCOUNTS_SESSION_STORE_FACTORY

.. autodata:: invenio_accounts.config.ACCOUNTS_SESSION_REDIS_URL

Password hashing
----------------
Invenio defaults to use PBKDF2 SHA512 algorithm for password hashing:

.. autodata:: invenio_accounts.config.SECURITY_PASSWORD_HASH

Invenio has support for storing hashes using many different algoritms. For
instance, by default Invenio also supports Invenio v1.x password hashes to make
migration from v1.x easier. Legacy v1.x password hashes will however be
automatically migrated to the new stronger algorithm the next time a user
login. You can control the supported and deprecated algorithms using the
following two configuration variables:

.. autodata:: invenio_accounts.config.SECURITY_PASSWORD_SCHEMES

.. autodata:: invenio_accounts.config.SECURITY_DEPRECATED_PASSWORD_SCHEMES

Captcha
-------
The user registration form can be protected by `ALTCHA <https://altcha.org>`_,
a privacy-friendly proof-of-work captcha. Challenges are issued and verified by
the application itself, without any third-party service.

.. autodata:: invenio_accounts.config.ACCOUNTS_ALTCHA_ENABLED

.. autodata:: invenio_accounts.config.ACCOUNTS_ALTCHA_HMAC_KEY

.. autodata:: invenio_accounts.config.ACCOUNTS_ALTCHA_ALGORITHM

.. autodata:: invenio_accounts.config.ACCOUNTS_ALTCHA_COST

.. autodata:: invenio_accounts.config.ACCOUNTS_ALTCHA_EXPIRES

reCAPTCHA (deprecated)
~~~~~~~~~~~~~~~~~~~~~~
Google `reCAPTCHA <https://www.google.com/recaptcha/>`_ has been replaced by
ALTCHA. For backward compatibility, setting both reCAPTCHA keys enables ALTCHA
(and ``form.recaptcha`` renders the ALTCHA widget in custom templates), and a
deprecation warning is emitted at start-up. These keys will be removed in a
future release:

.. autodata:: invenio_accounts.config.RECAPTCHA_PUBLIC_KEY

.. autodata:: invenio_accounts.config.RECAPTCHA_PRIVATE_KEY

Confirm it's you
----------------
Pages with sensitive settings, such as changing the email address or the
password, or creating API tokens, are locked until the user confirms it's
them. A box at the top of the page has a button that emails the user a
one-time link. The link brings them back to the same page, now unlocked.
Modules lock their views with :func:`invenio_accounts.reauth.reauth_required`
and show the box with the ``reauth_box`` macro (see
:mod:`invenio_accounts.reauth`).

It is on by default:

.. autodata:: invenio_accounts.config.ACCOUNTS_REAUTH_ENABLED

How long the link works, and how long the pages stay unlocked afterwards:

.. autodata:: invenio_accounts.config.ACCOUNTS_REAUTH_LINK_TTL

.. autodata:: invenio_accounts.config.ACCOUNTS_REAUTH_WINDOW

Sending links is rate limited per account, so nobody can flood a user's
mailbox. This needs Invenio-App's rate limiter:

.. autodata:: invenio_accounts.config.ACCOUNTS_REAUTH_SEND_RATELIMIT

.. autodata:: invenio_accounts.config.ACCOUNTS_REAUTH_SEND_RATELIMIT_MSG

The email:

.. autodata:: invenio_accounts.config.ACCOUNTS_REAUTH_EMAIL_SUBJECT

.. autodata:: invenio_accounts.config.ACCOUNTS_REAUTH_ACTIONS

The email body comes from ``security/email/reauth_link.txt`` and
``security/email/reauth_link.html``. You can override them like any other
template.

User tracking
-------------
Invenio-Accounts by default comes with user tracking enabled. The user tracking
can be disabled using the configuration variables:

.. autodata:: invenio_accounts.config.ACCOUNTS_SESSION_ACTIVITY_ENABLED

.. autodata:: invenio_accounts.config.SECURITY_TRACKABLE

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

**Cleaning session activity table**

If the session activity tracking is enabled you should also ensure that you
regularly clean the session tracking tables for expired sessions. You do this
by configuring a Celery Beat schedule similar to this:

.. code-block:: python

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

Templates
---------
You can customize many of the templates used to render user registration,
login, logout, email confirmations etc. Here are some few of the possiblities:

.. autodata:: invenio_accounts.config.SECURITY_LOGIN_USER_TEMPLATE

.. autodata:: invenio_accounts.config.SECURITY_REGISTER_USER_TEMPLATE

.. autodata:: invenio_accounts.config.SECURITY_RESET_PASSWORD_TEMPLATE

.. autodata:: invenio_accounts.config.SECURITY_CHANGE_PASSWORD_TEMPLATE

.. autodata:: invenio_accounts.config.SECURITY_FORGOT_PASSWORD_TEMPLATE

.. autodata:: invenio_accounts.config.SECURITY_SEND_CONFIRMATION_TEMPLATE

.. autodata:: invenio_accounts.config.SECURITY_SEND_LOGIN_TEMPLATE

URLs
----
You can also customize the URLs under which you register and login in case you
e.g. do not like the current naming:

.. autodata:: invenio_accounts.config.SECURITY_LOGIN_URL

.. autodata:: invenio_accounts.config.SECURITY_LOGOUT_URL

.. autodata:: invenio_accounts.config.SECURITY_REGISTER_URL

.. autodata:: invenio_accounts.config.SECURITY_RESET_URL

Feature flags
-------------
A lot of the behaviour of Invenio-Accounts can be enabled/disabled depending on
your current needs. Here are some of the feature flag options:

.. autodata:: invenio_accounts.config.SECURITY_REGISTERABLE

.. autodata:: invenio_accounts.config.SECURITY_RECOVERABLE

.. autodata:: invenio_accounts.config.SECURITY_CONFIRMABLE

.. autodata:: invenio_accounts.config.SECURITY_CHANGEABLE

.. autodata:: invenio_accounts.config.SECURITY_LOGIN_WITHOUT_CONFIRMATION
