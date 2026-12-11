# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Test confirming it's you with a link sent by email."""

import re
from urllib.parse import urlsplit

import pytest
from flask import session, url_for
from flask_security import url_for_security
from flask_security.utils import verify_password
from invenio_app.ext import InvenioApp
from invenio_db import db
from itsdangerous import URLSafeTimedSerializer

from invenio_accounts import reauth
from invenio_accounts.models import User
from invenio_accounts.reauth import (
    SESSION_REAUTH_AT_KEY,
    SESSION_REAUTH_LINK_KEY,
    TOKEN_SALT,
)
from invenio_accounts.testutils import (
    create_test_user,
    login_user_via_session,
    reauth_user_via_session,
)


@pytest.fixture()
def client(reauth_app):
    """Test client logged in as user@example.org."""
    with reauth_app.app_context():
        user = create_test_user(email="user@example.org")
        with reauth_app.test_client() as client:
            login_user_via_session(client, user=user)
            yield client


def _click_send_button(client, next_url="/locked-page", action="email"):
    """Submit the box's form, like clicking its button."""
    return client.post(
        url_for("invenio_accounts.reauth_send"),
        data={"reauth-next": next_url, "reauth-action": action},
    )


def _send_link(app, client, next_url="/locked-page", action="email"):
    """Click the box's button and return the link from the email."""
    with app.extensions["mail"].record_messages() as outbox:
        response = _click_send_button(client, next_url, action)
        assert response.status_code == 302
    assert len(outbox) == 1

    body = outbox[0].body
    match = re.search(r"http\S+/account/settings/reauth/confirm\?token=\S+", body)
    return match.group(0)


def _open_link(client, link):
    """Open the emailed link with ``client`` and return the response."""
    parts = urlsplit(link)
    return client.get(f"{parts.path}?{parts.query}")


def _flashes(client):
    """Return the flashed messages as ``(category, message)`` pairs."""
    with client.session_transaction() as sess:
        return sess.get("_flashes", [])


def _redirect_path(response):
    return urlsplit(response.location).path


def _end_the_window(app, client):
    """Move the confirmation back in time, past ACCOUNTS_REAUTH_WINDOW."""
    window = app.config["ACCOUNTS_REAUTH_WINDOW"].total_seconds()
    with client.session_transaction() as sess:
        confirmation = sess[SESSION_REAUTH_AT_KEY]
        confirmation["at"] -= window + 1
        sess[SESSION_REAUTH_AT_KEY] = confirmation


def _is_unlocked(client):
    return client.get("/protected").status_code == 200


#
# Locked views
#
def test_locked_post_goes_back_to_the_page(reauth_app, client):
    response = client.post(
        "/protected", headers={"Referer": "http://example.com/locked-page?a=1"}
    )
    assert response.status_code == 302
    assert response.location.endswith("/locked-page?a=1")
    assert _flashes(client)[0][0] == "warning"


def test_locked_request_without_referrer_goes_to_front_page(reauth_app, client):
    response = client.post("/protected")
    assert response.status_code == 302
    assert _redirect_path(response) == "/"


def test_referrer_from_another_site_is_ignored(reauth_app, client):
    response = client.post("/protected", headers={"Referer": "https://evil.org/form"})
    assert _redirect_path(response) == "/"
    assert urlsplit(response.location).netloc in ("", "example.com")


def test_only_listed_methods_are_locked(reauth_app, client):
    assert client.get("/protected-post").status_code == 200
    assert client.post("/protected-post").status_code == 302


def test_locked_api_request_gets_403(reauth_app, client):
    assert client.get("/protected-api").status_code == 200

    response = client.post("/protected-api")
    assert response.status_code == 403
    assert "confirm it's you" in response.get_json()["message"]

    reauth_user_via_session(client)
    assert client.post("/protected-api").status_code == 200


def test_reauth_user_via_session(reauth_app, client):
    assert not _is_unlocked(client)
    reauth_user_via_session(client)
    assert _is_unlocked(client)


#
# The emailed link
#
def test_link_unlocks_the_page(reauth_app, client):
    link = _send_link(reauth_app, client, next_url="/locked-page")

    response = _open_link(client, link)
    assert response.status_code == 302
    assert response.location.endswith("/locked-page")
    expected = ("success", "Thanks, it's you. You can now change your email address.")
    assert expected in _flashes(client)

    assert _is_unlocked(client)
    assert client.post("/protected-post").status_code == 200


def test_email_says_what_is_confirmed(reauth_app, client):
    with reauth_app.extensions["mail"].record_messages() as outbox:
        _click_send_button(client, action="email")

    message = outbox[0]
    assert message.recipients == ["user@example.org"]
    assert message.subject == "Confirm it's you"
    assert "wants to change your email address on your invenio account" in message.body
    assert "expires in 15 minutes" in message.body


def test_unknown_action_gets_a_general_text(reauth_app, client):
    with reauth_app.extensions["mail"].record_messages() as outbox:
        _click_send_button(client, action="send all your money")

    body = outbox[0].body
    assert "wants to make changes to your account" in body
    assert "money" not in body


def test_link_works_once(reauth_app, client):
    link = _send_link(reauth_app, client)
    _open_link(client, link)
    _end_the_window(reauth_app, client)
    assert not _is_unlocked(client)

    _open_link(client, link)
    assert _flashes(client)[-1][0] == "error"
    assert not _is_unlocked(client)


def test_link_opened_in_two_tabs_at_once(reauth_app, client, monkeypatch):
    """The other tab used the link between our check and our unlock."""
    link = _send_link(reauth_app, client)

    get_unexpired_link = reauth._get_unexpired_link

    def get_link_then_lose_it():
        pending_link = get_unexpired_link()
        session.pop(SESSION_REAUTH_LINK_KEY, None)
        return pending_link

    monkeypatch.setattr(reauth, "_get_unexpired_link", get_link_then_lose_it)

    response = _open_link(client, link)
    assert response.status_code == 302
    assert _is_unlocked(client)


def test_new_link_replaces_the_old_one(reauth_app, client):
    first_link = _send_link(reauth_app, client)
    second_link = _send_link(reauth_app, client)

    _open_link(client, first_link)
    assert not _is_unlocked(client)

    _open_link(client, second_link)
    assert _is_unlocked(client)


def test_expired_link(reauth_app, client):
    link = _send_link(reauth_app, client)
    ttl = reauth_app.config["ACCOUNTS_REAUTH_LINK_TTL"].total_seconds()
    with client.session_transaction() as sess:
        pending_link = sess[SESSION_REAUTH_LINK_KEY]
        pending_link["sent_at"] -= ttl + 1
        sess[SESSION_REAUTH_LINK_KEY] = pending_link

    _open_link(client, link)
    assert not _is_unlocked(client)


def test_link_opened_in_another_browser(reauth_app, client):
    link = _send_link(reauth_app, client)
    user = User.query.filter_by(email="user@example.org").one()

    other_browser = reauth_app.test_client()
    login_user_via_session(other_browser, user=user)
    _open_link(other_browser, link)
    assert not _is_unlocked(other_browser)

    # It still works in the browser that asked for it
    _open_link(client, link)
    assert _is_unlocked(client)


def test_link_of_another_user(reauth_app, client):
    link = _send_link(reauth_app, client)

    other_user = create_test_user(email="other@example.org")
    login_user_via_session(client, user=other_user)
    _open_link(client, link)
    assert not _is_unlocked(client)


def test_link_signed_with_another_key(reauth_app, client):
    _send_link(reauth_app, client)
    with client.session_transaction() as sess:
        pending_link = sess[SESSION_REAUTH_LINK_KEY]

    forger = URLSafeTimedSerializer("not-the-secret-key", salt=TOKEN_SALT)
    token = forger.dumps(
        {"user_id": pending_link["user_id"], "nonce": pending_link["nonce"]}
    )
    client.get(url_for("invenio_accounts.reauth_confirm", token=token))
    assert not _is_unlocked(client)


def test_unlock_ends_after_the_window(reauth_app, client):
    _open_link(client, _send_link(reauth_app, client))
    assert _is_unlocked(client)

    _end_the_window(reauth_app, client)
    assert not _is_unlocked(client)


def test_unlock_belongs_to_the_user(reauth_app, client):
    _open_link(client, _send_link(reauth_app, client))

    other_user = create_test_user(email="other@example.org")
    login_user_via_session(client, user=other_user)
    assert not _is_unlocked(client)


@pytest.mark.parametrize(
    "next_url", ["https://evil.org/", "//evil.org/", "/\\evil.org"]
)
def test_unsafe_next_url_is_replaced(reauth_app, client, next_url):
    with reauth_app.extensions["mail"].record_messages() as outbox:
        response = _click_send_button(client, next_url=next_url)
    assert _redirect_path(response) == "/"
    assert urlsplit(response.location).netloc in ("", "example.com")

    link = re.search(r"http\S+token=\S+", outbox[0].body).group(0)
    response = _open_link(client, link)
    assert _redirect_path(response) == "/"
    assert urlsplit(response.location).netloc in ("", "example.com")


def test_user_without_email_is_refused(reauth_app, client):
    user = User.query.filter_by(email="user@example.org").one()
    user._email = None
    db.session.commit()

    with reauth_app.extensions["mail"].record_messages() as outbox:
        _click_send_button(client)
    assert outbox == []
    assert _flashes(client)[-1][0] == "error"


def test_send_rate_limit(reauth_app, client):
    reauth_app.config["ACCOUNTS_REAUTH_SEND_RATELIMIT"] = "1 per minute"
    InvenioApp(reauth_app)

    _send_link(reauth_app, client)
    with reauth_app.extensions["mail"].record_messages() as outbox:
        _click_send_button(client)
    assert outbox == []
    assert "Too many confirmation links" in _flashes(client)[-1][1]


def test_send_without_rate_limiter(reauth_app, client, caplog):
    # The default limit is set, but Invenio-App's limiter is not available
    assert reauth_app.config["ACCOUNTS_REAUTH_SEND_RATELIMIT"]
    assert "invenio-app" not in reauth_app.extensions
    _send_link(reauth_app, client)
    _send_link(reauth_app, client)
    assert "rate limit (ACCOUNTS_REAUTH_SEND_RATELIMIT) is not applied" in caplog.text


#
# The box
#
def test_box_shows_the_button_then_check_your_email(reauth_app, client):
    page = client.get("/locked-page").get_data(as_text=True)
    assert "Change e-mail" in page
    assert "form is locked" in page

    link = _send_link(reauth_app, client, next_url="/locked-page")
    page = client.get("/locked-page").get_data(as_text=True)
    assert "Check your email." in page
    assert "Resend link" in page
    assert "user@example.org" in page

    _open_link(client, link)
    page = client.get("/locked-page").get_data(as_text=True)
    assert "Change e-mail" not in page
    assert "Check your email." not in page
    assert "form is unlocked" in page


def test_box_on_another_page_still_shows_the_button(reauth_app, client):
    _send_link(reauth_app, client, next_url="/account/settings/other/")

    page = client.get("/locked-page").get_data(as_text=True)
    assert "Change e-mail" in page
    assert "Check your email." not in page


def test_box_form_comes_back_to_the_page(reauth_app, client):
    page = client.get("/locked-page?tab=1").get_data(as_text=True)
    assert 'value="/locked-page?tab=1"' in page
    assert 'value="email"' in page


#
# Turned off
#
def test_turned_off(reauth_disabled_app):
    with reauth_disabled_app.app_context():
        user = create_test_user(email="user@example.org")
        with reauth_disabled_app.test_client() as client:
            login_user_via_session(client, user=user)

            assert client.post("/protected").status_code == 200
            assert client.post("/protected-api").status_code == 200

            page = client.get("/locked-page").get_data(as_text=True)
            assert "Change e-mail" not in page
            assert "form is unlocked" in page

    assert "invenio_accounts.reauth_send" not in reauth_disabled_app.view_functions


#
# Change password
#
def test_change_password_is_locked(reauth_app, client):
    url = url_for_security("change_password")
    path = urlsplit(url).path
    page = client.get(path).get_data(as_text=True)
    assert "<fieldset disabled>" in page

    data = {
        "password": "123456",
        "new_password": "new-password",
        "new_password_confirm": "new-password",
    }
    response = client.post(path, data=data, headers={"Referer": url})
    assert response.status_code == 302
    assert _redirect_path(response) == path
    user = User.query.filter_by(email="user@example.org").one()
    assert verify_password("123456", user.password)

    reauth_user_via_session(client)
    page = client.get(path).get_data(as_text=True)
    assert "<fieldset disabled>" not in page

    client.post(path, data=data)
    user = User.query.filter_by(email="user@example.org").one()
    assert verify_password("new-password", user.password)


def test_change_password_is_not_locked_when_turned_off(reauth_disabled_app):
    with reauth_disabled_app.app_context():
        user = create_test_user(email="user@example.org")
        with reauth_disabled_app.test_client() as client:
            login_user_via_session(client, user=user)

            data = {
                "password": "123456",
                "new_password": "new-password",
                "new_password_confirm": "new-password",
            }
            client.post(url_for_security("change_password"), data=data)

            user = User.query.filter_by(email="user@example.org").one()
            assert verify_password("new-password", user.password)
