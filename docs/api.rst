..
    SPDX-FileCopyrightText: 2015-2026 CERN.
    SPDX-License-Identifier: MIT

API Docs
========

Extension
---------

.. automodule:: invenio_accounts.ext
   :members:

Administration
--------------

.. automodule:: invenio_accounts.admin
   :members:

Datastore
---------

.. automodule:: invenio_accounts.datastore
   :members:

Confirm it's you
----------------

.. automodule:: invenio_accounts.reauth
   :members: reauth_required, reauth_required_api, is_reauth_fresh,
      is_reauth_locked, is_reauth_enabled, reauth_redirect,
      reauth_locked_response, send_reauth_link, confirm_reauth_link,
      get_reauth_box, get_reauth_action_text, clear_reauth, is_safe_next_url,
      ReauthError

Errors
------

.. automodule:: invenio_accounts.errors
   :members:


Forms
-----

.. automodule:: invenio_accounts.forms
   :members:

Hash
----

.. automodule:: invenio_accounts.hash
   :members:

Models
------

.. automodule:: invenio_accounts.models
   :members:


Utils
-----

.. automodule:: invenio_accounts.utils
   :members:

Testing utils
-------------

.. automodule:: invenio_accounts.testutils
  :members:

Tasks
-----

.. autotask:: invenio_accounts.tasks.send_security_email
.. autotask:: invenio_accounts.tasks.clean_session_table

Views
-----

.. automodule:: invenio_accounts.views.security
   :members:

.. automodule:: invenio_accounts.views.settings
   :members:
