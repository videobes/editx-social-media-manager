"""Provision the two owner-operated accounts and expose their workspace metadata."""
from contextlib import closing
import os

import click
from flask import Blueprint, abort, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from account_email import enabled as smtp_enabled
from integrations import is_general_admin

blueprint = Blueprint("homologation", __name__, url_prefix="/api")
SCHEMAS = (
    """CREATE TABLE IF NOT EXISTS companies (
       id INTEGER PRIMARY KEY, name TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""",
    """CREATE TABLE IF NOT EXISTS company_members (
       user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
       company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE)""",
    """CREATE TABLE IF NOT EXISTS homologation_accounts (
       user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
       role TEXT NOT NULL UNIQUE CHECK(role IN ('administrator','client')),
       provisioned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""",
)


def db():
    from app import get_db_connection

    return closing(get_db_connection())


def collect_account(label, previous_hash=None):
    from app import auth_fields

    email = click.prompt(f"E-mail {label}")
    name = click.prompt(f"Nome {label}")
    password = click.prompt(f"Senha {label}", hide_input=True, confirmation_prompt=True)
    if previous_hash and check_password_hash(previous_hash, password):
        raise click.ClickException("Escolha uma senha diferente para cada conta.")
    fields = auth_fields({"email": email, "name": name, "password": password}, needs_name=True)
    if not fields:
        raise click.ClickException("Informe e-mail, nome e senha com 12 a 256 caracteres válidos.")
    normalized_email, _, display_name = fields
    return normalized_email, generate_password_hash(password), display_name


@click.command("provision-homologation")
def provision_homologation():
    """Create exactly one general administrator and one isolated test client."""
    admin = collect_account("do administrador")
    client = collect_account("do cliente", previous_hash=admin[1])
    company = click.prompt("Nome da empresa de teste", default="EditX Homologação").strip()
    if admin[0] == client[0] or not 1 <= len(company) <= 120:
        raise click.ClickException("Use dois e-mails diferentes e um nome de empresa válido.")
    with db() as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        if conn.execute("SELECT 1 FROM homologation_accounts").fetchone():
            raise click.ClickException("O par de homologação já foi provisionado.")
        if conn.execute("SELECT 1 FROM users WHERE email IN (?,?)", (admin[0], client[0])).fetchone():
            raise click.ClickException("Use endereços ainda não cadastrados no EditX.")
        admin_id = conn.execute("INSERT INTO users(email,password_hash,name) VALUES (?,?,?)", admin).lastrowid
        client_id = conn.execute("INSERT INTO users(email,password_hash,name) VALUES (?,?,?)", client).lastrowid
        company_id = conn.execute("INSERT INTO companies(name) VALUES (?)", (company,)).lastrowid
        conn.execute("INSERT INTO general_admins(user_id) VALUES (?)", (admin_id,))
        conn.execute("INSERT INTO company_members(user_id,company_id) VALUES (?,?)", (client_id, company_id))
        conn.executemany("INSERT INTO homologation_accounts(user_id,role) VALUES (?,?)",
                         ((admin_id, "administrator"), (client_id, "client")))
    click.echo("Administrador geral e cliente de homologação criados com ativação administrativa individual.")


@blueprint.get("/workspace")
@jwt_required()
def workspace():
    with db() as conn:
        company = conn.execute("""SELECT c.id,c.name FROM companies c JOIN company_members m ON m.company_id=c.id
                                WHERE m.user_id=?""", (get_jwt_identity(),)).fetchone()
    return jsonify(company=dict(company) if company else None)


@blueprint.get("/admin/overview")
@jwt_required()
def admin_overview():
    if not is_general_admin(get_jwt_identity()):
        abort(403)
    with db() as conn:
        companies = conn.execute("""SELECT c.id,c.name,c.created_at,COUNT(m.user_id) AS members FROM companies c
                                  LEFT JOIN company_members m ON m.company_id=c.id
                                  GROUP BY c.id ORDER BY c.id DESC LIMIT 100""").fetchall()
        users = conn.execute("""SELECT u.id,u.name,u.email,c.name AS company,
                              a.user_id IS NOT NULL AS is_general_admin,
                              COALESCE(s.pending_verification,0) AS pending_verification,
                              h.role AS homologation_role
                              FROM users u LEFT JOIN general_admins a ON a.user_id=u.id
                              LEFT JOIN account_security s ON s.user_id=u.id
                              LEFT JOIN homologation_accounts h ON h.user_id=u.id
                              LEFT JOIN company_members m ON m.user_id=u.id
                              LEFT JOIN companies c ON c.id=m.company_id ORDER BY u.id DESC LIMIT 100""").fetchall()
        metrics = {
            "sympla_events": conn.execute("SELECT count(*) FROM sympla_events").fetchone()[0],
            "editorial_drafts": conn.execute("SELECT count(*) FROM editorial_drafts").fetchone()[0],
        }
    return jsonify(companies=[dict(row) for row in companies], users=[dict(row) for row in users],
                   automations=metrics, smtp_configured=smtp_enabled(),
                   registration_enabled=os.environ.get("EDITX_ALLOW_REGISTRATION") == "true")
