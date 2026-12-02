# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""JS/CSS Webpack bundles for Invenio-Accounts."""

from invenio_assets.webpack import WebpackBundle

accounts = WebpackBundle(
    __name__,
    "assets",
    entry={
        "invenio-accounts-altcha": "./js/invenio_accounts/altcha.js",
    },
    dependencies={
        "altcha": "^3.5.0",
    },
    aliases={"@js/invenio_accounts": "js/invenio_accounts"},
)
