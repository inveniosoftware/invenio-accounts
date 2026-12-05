<!--
SPDX-FileCopyrightText: 2015-2018 CERN.
SPDX-FileCopyrightText: 2026 California Institute of Technology.
SPDX-License-Identifier: MIT
-->

# Invenio-Accounts

[![License](https://img.shields.io/github/license/inveniosoftware/invenio-accounts.svg)](https://github.com/inveniosoftware/invenio-accounts/blob/master/LICENSE)
[![CI](https://github.com/inveniosoftware/invenio-accounts/workflows/CI/badge.svg)](https://github.com/inveniosoftware/invenio-accounts/actions?query=workflow%3ACI)
[![Release](https://img.shields.io/pypi/v/invenio-accounts.svg)](https://pypi.org/pypi/invenio-accounts)

Invenio user management and authentication.

Features:

- User and role management.
- User registration, password reset/recovery and email verification.
- Administration interface and CLI for managing users.
- Session based authentication with session theft protection support.
- Strong cryptographic password hashing with support for migrating password
  hashes (including Invenio v1.x) to new stronger algorithms.
- Session activity tracking allowing users to e.g. logout of all devices.
- Server-side session management.
- JSON Web Token encoding and decoding support useful for e.g. CSRF-protection
  in REST APIs.

Invenio-Accounts relies on the following community packages to do all the
heavy-lifting:

- [Flask-Security](https://flask-security.readthedocs.io)
- [Flask-Login](https://flask-login.readthedocs.io/)
- [Flask-Principal](https://pythonhosted.org/Flask-Principal/)
- [Flask-KVSession](http://pythonhosted.org/Flask-KVSession/)
- [Passlib](https://passlib.readthedocs.io/)

- Free software: MIT license
- Documentation: https://inveniosoftware.github.io/invenio-accounts/

## Installation

Invenio-Accounts is on PyPI so all you need is:

```console
$ pip install invenio-accounts
```
