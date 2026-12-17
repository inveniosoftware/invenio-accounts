# SPDX-FileCopyrightText: 2015-2023 CERN.
# SPDX-FileCopyrightText: 2024-2026 Graz University of Technology.
# SPDX-FileCopyrightText: 2025 KTH Royal Institute of Technology.
# SPDX-License-Identifier: MIT

"""Command Line Interface for accounts."""

import json
from datetime import datetime, timezone
from functools import wraps

import click
from flask import current_app
from flask.cli import with_appcontext
from flask_security.forms import ConfirmRegisterForm
from flask_security.utils import hash_password
from invenio_db import db
from werkzeug.datastructures import MultiDict
from werkzeug.local import LocalProxy

try:
    # psycopg >= 3
    from psycopg.errors import UniqueViolation
except ImportError:
    # psycopg < 3
    from psycopg2.errors import UniqueViolation

from .models import DomainCategory

_datastore = LocalProxy(lambda: current_app.extensions["security"].datastore)


def commit(fn):
    """Commit changes in datastore (used as a decorator)."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        fn(*args, **kwargs)
        _datastore.commit()

    return wrapper


@click.group()
def users():
    """User commands."""


@click.group()
def roles():
    """Role commands."""


@click.group()
def domains():
    """Domain commands."""


@users.command("create")
@click.argument("email")
@click.password_option()
@click.option("-a", "--active", default=False, is_flag=True)
@click.option("-c", "--confirm", default=False, is_flag=True)
@click.option("-p", "--profile")
@click.option("-u", "--username", help="Username for the new user account")
@with_appcontext
@commit
def users_create(email, password, active, confirm, profile, username):
    """Create a user."""
    kwargs = dict(email=email, password=password, active="y" if active else "")
    if username is not None:
        kwargs["username"] = username

    form = ConfirmRegisterForm(MultiDict(kwargs), meta={"csrf": False})

    if form.validate():
        kwargs["password"] = hash_password(kwargs["password"])
        kwargs["active"] = active
        if confirm:
            kwargs["confirmed_at"] = datetime.now(timezone.utc)
        if profile:
            kwargs["user_profile"] = json.loads(profile)
        _datastore.create_user(**kwargs)
        click.secho("User created successfully.", fg="green")
        kwargs["password"] = "****"
        click.echo(kwargs)
    else:
        raise click.UsageError("Error creating user. %s" % form.errors)


@roles.command("create")
@click.argument("name")
@click.option("-d", "--description", default=None)
@with_appcontext
@commit
def roles_create(**kwargs):
    """Create a role."""
    try:
        _datastore.create_role(id=kwargs["name"], **kwargs)
        click.secho('Role "%(name)s" created successfully.' % kwargs, fg="green")
    except UniqueViolation:
        db.session.rollback()
        click.secho('Role "%(name)s" already existed.' % kwargs, fg="green")
    except Exception:
        db.session.rollback()
        click.secho('Role "%(name)s" already existed.' % kwargs, fg="green")


@roles.command("add")
@click.argument("user")
@click.argument("role")
@with_appcontext
@commit
def roles_add(user, role):
    """Add user to role."""
    user, role = _datastore._prepare_role_modify_args(user, role)
    if user is None:
        raise click.UsageError("Cannot find user.")
    if role is None:
        raise click.UsageError("Cannot find role.")
    if not role.is_managed:
        click.secho(
            'Role "{0}" is externally managed. Cannot perform CLI actions on it.'.format(
                role
            ),
            fg="red",
        )
        return
    if _datastore.add_role_to_user(user, role):
        click.secho(
            f"Role '{role}' added to user '{user}' successfully.",
            fg="green",
        )
    else:
        raise click.secho("User already associated to role.", fg="green")


@roles.command("remove")
@click.argument("user")
@click.argument("role")
@with_appcontext
@commit
def roles_remove(user, role):
    """Remove user from role."""
    user, role = _datastore._prepare_role_modify_args(user, role)
    if user is None:
        raise click.UsageError("Cannot find user.")
    if role is None:
        raise click.UsageError("Cannot find role.")
    if not role.is_managed:
        click.secho(
            'Role "{0}" is externally managed. Cannot perform CLI actions on it.'.format(
                role
            ),
            fg="red",
        )
        return
    if _datastore.remove_role_from_user(user, role):
        click.secho(
            'Role "{0}" removed from user "{1}" ' "successfully.".format(role, user),
            fg="green",
        )
    else:
        raise click.UsageError("Cannot remove role from user.")


@users.command("activate")
@click.argument("user")
@with_appcontext
@commit
def users_activate(user):
    """Activate a user."""
    user_obj = _datastore.get_user(user)
    if user_obj is None:
        raise click.UsageError("ERROR: User not found.")
    if _datastore.activate_user(user_obj):
        click.secho('User "%s" has been activated.' % user, fg="green")
    else:
        click.secho('User "%s" was already activated.' % user, fg="yellow")


@users.command("deactivate")
@click.argument("user")
@with_appcontext
@commit
def users_deactivate(user):
    """Deactivate a user."""
    user_obj = _datastore.get_user(user)
    if user_obj is None:
        raise click.UsageError("ERROR: User not found.")
    if _datastore.deactivate_user(user_obj):
        click.secho('User "%s" has been deactivated.' % user, fg="green")
    else:
        click.secho('User "%s" was already deactivated.' % user, fg="yellow")


@domains.command("create")
@click.argument("domain")
@with_appcontext
def domains_create(domain):
    """Create domain."""
    try:
        domain_category = DomainCategory.create(domain.lower())
        db.session.merge(domain_category)
        db.session.commit()
    except Exception as error:
        click.secho(f"Domain {domain} creating failed with {error}", fg="red")
    else:
        click.secho(f"Domain {domain} created successfully", fg="green")
