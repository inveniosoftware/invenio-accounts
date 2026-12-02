# SPDX-FileCopyrightText: 2015-2026 CERN.
# SPDX-FileCopyrightText: 2024-2025 Graz University of Technology.
# SPDX-FileCopyrightText: 2026 CESNET z.s.p.o.
# SPDX-License-Identifier: MIT


"""Pytest configuration."""

import os
import shutil
import tempfile

import pytest
from flask import Flask, render_template_string
from flask_admin import Admin
from flask_celeryext import FlaskCeleryExt
from flask_login import login_required
from flask_mail import Mail
from flask_webpackext.manifest import (
    JinjaManifest,
    JinjaManifestEntry,
    JinjaManifestLoader,
)
from invenio_assets import InvenioAssets
from invenio_db import InvenioDB, db
from invenio_i18n import Babel, InvenioI18N
from invenio_rest import InvenioREST
from invenio_theme import InvenioTheme
from simplekv.memory.redisstore import RedisStore
from sqlalchemy_utils.functions import create_database, database_exists, drop_database
from webargs import fields
from werkzeug.exceptions import NotFound

from invenio_accounts import InvenioAccounts, InvenioAccountsREST, InvenioAccountsUI
from invenio_accounts.admin import role_adminview, session_adminview, user_adminview
from invenio_accounts.reauth import reauth_required, reauth_required_api
from invenio_accounts.testutils import create_test_user
from invenio_accounts.views.rest import RegisterView, create_rest_blueprint, use_kwargs
from invenio_accounts.views.settings import create_settings_blueprint


#
# Mock the webpack manifest to avoid having to compile the full assets.
#
class MockJinjaManifest(JinjaManifest):
    """Mock manifest."""

    def __getitem__(self, key):
        """Get a manifest entry."""
        return JinjaManifestEntry(key, [key])

    def __getattr__(self, name):
        """Get a manifest entry."""
        return JinjaManifestEntry(name, [name])


class MockManifestLoader(JinjaManifestLoader):
    """Manifest loader creating a mocked manifest."""

    def load(self, filepath):
        """Load the manifest."""
        return MockJinjaManifest()


def _app_factory(config=None):
    """Application factory."""
    # TODO use the fixtures from pytest-invenio instead
    instance_path = tempfile.mkdtemp()
    app = Flask("testapp", instance_path=instance_path)
    icons = {
        "semantic-ui": {
            "key": "key icon",
            "link": "linkify icon",
            "shield": "shield alternate icon",
            "user": "user icon",
            "codepen": "codepen icon",
            "cogs": "cogs icon",
            "*": "{} icon",
        },
        "bootstrap3": {
            "key": "fa fa-key fa-fw",
            "link": "fa fa-link fa-fw",
            "shield": "fa fa-shield fa-fw",
            "user": "fa fa-user fa-fw",
            "codepen": "fa fa-codepen fa-fw",
            "cogs": "fa fa-cogs fa-fw",
            "*": "fa fa-{} fa-fw",
        },
    }

    app.config.update(
        ACCOUNTS_USE_CELERY=False,
        ACCOUNTS_LOCAL_LOGIN_ENABLED=True,
        APP_THEME=["semantic-ui"],
        THEME_ICONS=icons,
        CELERY_TASK_ALWAYS_EAGER=True,
        CELERY_CACHE_BACKEND="memory",
        CELERY_TASK_EAGER_PROPAGATES=True,
        CELERY_RESULT_BACKEND="cache",
        LOGIN_DISABLED=False,
        MAIL_SUPPRESS_SEND=True,
        # Flask-Limiter is a process-wide singleton that keeps the last app's
        # RATELIMIT_ENABLED when an app does not set it, so set it explicitly.
        RATELIMIT_ENABLED=True,
        SECRET_KEY="CHANGE_ME",
        SECURITY_PASSWORD_SALT="CHANGE_ME_ALSO",
        SECURITY_CONFIRM_EMAIL_WITHIN="2 seconds",
        SECURITY_RESET_PASSWORD_WITHIN="2 seconds",
        SECURITY_CHANGEABLE=True,
        SECURITY_RECOVERABLE=True,
        SECURITY_REGISTERABLE=True,
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "SQLALCHEMY_DATABASE_URI", "sqlite:///test.db"
        ),
        SERVER_NAME="example.com",
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        ACCOUNTS_SITENAME="invenio",
        ACCOUNTS_BASE_TEMPLATE="invenio_accounts/base.html",
        ACCOUNTS_SETTINGS_TEMPLATE="invenio_accounts/settings/base.html",
        ACCOUNTS_COVER_TEMPLATE="invenio_accounts/base_cover.html",
        WEBPACKEXT_MANIFEST_LOADER=MockManifestLoader,
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_DOMAIN="example.com",
    )

    app.config.update(config or {})
    Babel(app)
    Mail(app)
    InvenioDB(app)
    InvenioI18N(app)
    InvenioAssets(app)
    InvenioTheme(app)

    # it overrides the custom error handler set by InvenioTheme, by setting it
    # back to the default 404 error handler.
    app.register_error_handler(404, NotFound)

    def delete_user_from_cache(exception):
        """Delete user from `flask.g` when the request is tearing down.

        Flask-login==0.6.2 changed the way the user is saved i.e uses `flask.g`.
        Flask.g is pointing to the application context which is initialized per
        request. That said, `pytest-flask` is pushing an application context on each
        test initialization that causes problems as subsequent requests during a test
        are detecting the active application request and not popping it when the
        sub-request is tearing down. That causes the logged in user to remain cached
        for the whole duration of the test. To fix this, we add an explicit teardown
        handler that will pop out the logged in user in each request and it will force
        the user to be loaded each time.
        """
        from flask import g

        if "_login_user" in g:
            del g._login_user

    app.teardown_request(delete_user_from_cache)

    return app


def _database_setup(app, request):
    """Set up the database."""
    with app.app_context():
        if not database_exists(
            str(db.engine.url.render_as_string(hide_password=False))
        ):
            create_database(str(db.engine.url.render_as_string(hide_password=False)))
        db.create_all()

    def teardown():
        with app.app_context():
            if database_exists(
                str(db.engine.url.render_as_string(hide_password=False))
            ):
                drop_database(str(db.engine.url.render_as_string(hide_password=False)))
            # Delete sessions in kvsession store
            if hasattr(app, "kvsession_store") and isinstance(
                app.kvsession_store, RedisStore
            ):
                app.kvsession_store.redis.flushall()
        shutil.rmtree(app.instance_path)

    request.addfinalizer(teardown)
    return app


@pytest.fixture()
def base_app(request):
    """Flask application fixture."""
    app = _app_factory()
    _database_setup(app, request)
    yield app


@pytest.fixture()
def app(request):
    """Flask application fixture with Invenio Accounts."""
    app = _app_factory()
    app.config.update(ACCOUNTS_USERINFO_HEADERS=True)
    InvenioAccounts(app)

    app.register_blueprint(create_settings_blueprint(app))

    _database_setup(app, request)
    yield app


@pytest.fixture()
def api(request):
    """Flask application fixture."""
    api_app = _app_factory(
        dict(
            SQLALCHEMY_DATABASE_URI=os.environ.get(
                "SQLALCHEMY_DATABASE_URI", "sqlite:///test.db"
            ),
            SERVER_NAME="localhost",
            TESTING=True,
            SESSION_COOKIE_DOMAIN="localhost",
        )
    )

    InvenioREST(api_app)
    InvenioAccountsREST(api_app)
    api_app.register_blueprint(create_rest_blueprint(api_app))

    _database_setup(api_app, request)

    yield api_app


@pytest.fixture()
def app_with_redis_url(request):
    """Flask application fixture with Invenio Accounts."""
    app = _app_factory(dict(ACCOUNTS_SESSION_REDIS_URL="redis://localhost:6379/0"))
    app.config.update(ACCOUNTS_USERINFO_HEADERS=True)
    InvenioAccounts(app)

    app.register_blueprint(create_settings_blueprint(app))

    _database_setup(app, request)
    yield app


@pytest.fixture()
def ui_app_no_db():
    """Flask application fixture with Invenio-Accounts UI, no database."""
    app = Flask("ui_app_no_db")
    app.config.update(
        SECRET_KEY="CHANGE_ME",
        SQLALCHEMY_DATABASE_URI="sqlite://",
        TESTING=True,
    )
    InvenioAccountsUI(app)
    return app


@pytest.fixture()
def app_with_flexible_registration(request):
    """Flask application fixture with Invenio Accounts."""

    class MyRegisterView(RegisterView):
        post_args = {**RegisterView.post_args, "active": fields.Boolean(required=True)}

        @use_kwargs(post_args)
        def post(self, **kwargs):
            """Register a user."""
            return self._post(**kwargs)

    api_app = _app_factory()
    InvenioREST(api_app)
    InvenioAccountsREST(api_app)

    api_app.config["ACCOUNTS_REST_AUTH_VIEWS"]["register"] = MyRegisterView

    api_app.register_blueprint(create_rest_blueprint(api_app))

    _database_setup(api_app, request)
    yield api_app


@pytest.fixture
def task_app(request):
    """Flask application with Celery enabled."""
    app = _app_factory(
        dict(
            ACCOUNTS_USE_CELERY=True,
            MAIL_SUPPRESS_SEND=True,
        )
    )
    FlaskCeleryExt(app)
    InvenioAccounts(app)
    _database_setup(app, request)
    return app


@pytest.fixture
def admin_view(app):
    """Admin view fixture."""
    assert isinstance(role_adminview, dict)
    assert isinstance(user_adminview, dict)
    assert isinstance(session_adminview, dict)

    assert "model" in role_adminview
    assert "modelview" in role_adminview
    assert "model" in user_adminview
    assert "modelview" in user_adminview
    assert "model" in session_adminview
    assert "modelview" in session_adminview

    admin = Admin(app, name="Test")

    user_adminview_copy = dict(user_adminview)
    user_model = user_adminview_copy.pop("model")
    user_view = user_adminview_copy.pop("modelview")
    admin.add_view(user_view(user_model, db.session, **user_adminview_copy))

    admin.add_view(
        session_adminview["modelview"](
            session_adminview["model"],
            db.session,
            category=session_adminview["category"],
        )
    )


@pytest.fixture()
def users(app):
    """Create users."""
    user1 = create_test_user(email="INFO@inveniosoftware.org", password="tester")
    user2 = create_test_user(email="info2@invenioSOFTWARE.org", password="tester2")

    return [
        {
            "email": user1.email,
            "id": user1.id,
            "password": user1.password_plaintext,
            "obj": user1,
        },
        {
            "email": user2.email,
            "id": user2.id,
            "password": user2.password_plaintext,
            "obj": user2,
        },
    ]


def _protected():
    return "protected"


def _locked_page():
    """A page with the unlock box, like the Email or Applications pages."""
    return render_template_string(
        '{% from "invenio_accounts/settings/reauth_box.html" import reauth_box %}'
        '{{ reauth_box("email", "Change e-mail") }}'
        "{% if is_reauth_locked() %}form is locked{% else %}form is unlocked{% endif %}"
    )


def _make_reauth_app(request, config):
    """Return an application with views locked until the user confirms it's them."""
    app_config = {
        "APP_ENABLE_SECURE_HEADERS": False,
        "RATELIMIT_STORAGE_URI": "memory://",
    }
    app_config.update(config)
    app = _app_factory(app_config)
    InvenioAccounts(app)
    app.register_blueprint(create_settings_blueprint(app))

    app.add_url_rule(
        "/protected",
        "protected",
        login_required(reauth_required()(_protected)),
        methods=["GET", "POST"],
    )
    app.add_url_rule(
        "/protected-post",
        "protected_post",
        login_required(reauth_required(methods=["POST"])(_protected)),
        methods=["GET", "POST"],
    )
    app.add_url_rule(
        "/protected-api",
        "protected_api",
        login_required(reauth_required_api(methods=["POST"])(_protected)),
        methods=["GET", "POST"],
    )
    app.add_url_rule("/locked-page", "locked_page", login_required(_locked_page))

    _database_setup(app, request)
    return app


@pytest.fixture()
def reauth_app(request):
    """Application with views locked until the user confirms it's them."""
    return _make_reauth_app(request, {})


@pytest.fixture()
def reauth_disabled_app(request):
    """The same application, with the confirmation turned off."""
    return _make_reauth_app(request, {"ACCOUNTS_REAUTH_ENABLED": False})
