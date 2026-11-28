import click
import smtplib
import account_email
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime, timedelta
import json
import hashlib
import hmac
import time
from contextlib import closing

from edit_art import LAYOUT_SCHEMA, SCHEMA as ART_SCHEMA, blueprint as art_blueprint
from sympla import HISTORY_SCHEMA, SCHEMA as SYMPLA_SCHEMA, blueprint as sympla_blueprint
from integrations import SCHEMAS as INTEGRATION_SCHEMAS, blueprint as integrations_blueprint, is_general_admin, set_general_admin
import google_business
import editorial
import homologation

app = Flask(__name__)
app.register_blueprint(art_blueprint)
app.register_blueprint(sympla_blueprint)
app.register_blueprint(integrations_blueprint)
app.register_blueprint(account_email.blueprint)
app.register_blueprint(editorial.blueprint)
app.register_blueprint(homologation.blueprint)
app.cli.add_command(homologation.provision_homologation)
app.cli.add_command(set_general_admin)

# Configurações
app.config['JWT_SECRET_KEY'] = os.environ['EDITX_JWT_SECRET']
app.config['MAX_CONTENT_LENGTH'] = 256 * 1024
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)

# Inicializar extensões
jwt = JWTManager(app)


@jwt.token_in_blocklist_loader
def stale_session(_header, payload):
    pending, version = account_email.security(payload["sub"])
    return pending or payload.get("session_version", 0) != version

if dev_origin := os.environ.get('EDITX_DEV_ORIGIN'):
    CORS(app, origins=[dev_origin])

# Configuração do banco de dados
DATABASE = os.environ.get('EDITX_DATABASE', 'social_media.db')

def get_db_connection():
    """Conecta ao banco de dados SQLite"""
    conn = sqlite3.connect(DATABASE)
    conn.execute('PRAGMA foreign_keys = ON')
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Inicializa o banco de dados com as tabelas necessárias"""
    conn = get_db_connection()
    
    # Tabela de usuários
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            name VARCHAR(255) NOT NULL,
            avatar_url VARCHAR(255),
            plan VARCHAR(50) DEFAULT 'free',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de contas de redes sociais
    conn.execute('''
        CREATE TABLE IF NOT EXISTS social_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            platform VARCHAR(50) NOT NULL,
            account_name VARCHAR(255) NOT NULL,
            account_username VARCHAR(255),
            access_token TEXT,
            refresh_token TEXT,
            expires_at DATETIME,
            active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Tabela de posts
    conn.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            image_url VARCHAR(255),
            platforms TEXT NOT NULL,
            post_types TEXT NOT NULL,
            scheduled_date DATETIME NOT NULL,
            status VARCHAR(50) DEFAULT 'scheduled',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            published_at DATETIME,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS authentication_attempts (
            bucket TEXT NOT NULL,
            period INTEGER NOT NULL,
            count INTEGER NOT NULL,
            PRIMARY KEY (bucket, period)
        )
    """)
    conn.execute(ART_SCHEMA)
    conn.execute(LAYOUT_SCHEMA)
    conn.execute(SYMPLA_SCHEMA)
    conn.execute(HISTORY_SCHEMA)
    conn.execute(editorial.SCHEMA)
    for schema in (*INTEGRATION_SCHEMAS, *account_email.SCHEMAS, *homologation.SCHEMAS):
        conn.execute(schema)
    conn.execute("""
        INSERT OR IGNORE INTO sympla_event_revisions (user_id, original_id, revision, payload)
        SELECT user_id, original_id, revision, payload FROM sympla_events
    """)
    conn.commit()
    conn.close()

# Rotas de Autenticação

def auth_fields(payload, needs_name=False):
    if not isinstance(payload, dict):
        return None
    email = payload.get("email")
    password = payload.get("password")
    name = payload.get("name") if needs_name else ""
    if not all(isinstance(value, str) for value in (email, password, name)):
        return None
    email, name = email.strip().lower(), name.strip()
    local, separator, domain = email.partition("@")
    if not separator or not local or "." not in domain or "@" in domain or len(email) > 254:
        return None
    if any(char.isspace() or ord(char) < 32 for char in email):
        return None
    if not 1 <= len(password) <= 256 or (needs_name and (len(password) < 12 or not 1 <= len(name) <= 120)):
        return None
    return email, password, name


def allow_auth_attempt(operation, email):
    period = int(time.time()) // 600
    email_tag = hmac.new(app.config["JWT_SECRET_KEY"].encode(), email.encode(), hashlib.sha256).hexdigest()
    buckets = [(operation, 120), (f"{operation}:{email_tag}", 12)]
    with closing(get_db_connection()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM authentication_attempts WHERE period < ?", (period - 1,))
        for bucket, limit in buckets:
            count = conn.execute("""
                INSERT INTO authentication_attempts (bucket, period, count) VALUES (?, ?, 1)
                ON CONFLICT (bucket, period) DO UPDATE SET count = count + 1
                RETURNING count
            """, (bucket, period)).fetchone()[0]
            if count > limit:
                return False
    return True


@app.after_request
def prevent_api_caching(response):
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def create_user(email, password, name, pending=False):
    with closing(get_db_connection()) as conn, conn:
        result = conn.execute(
            "INSERT INTO users (email, password_hash, name) VALUES (?, ?, ?) "
            "ON CONFLICT(email) DO NOTHING RETURNING id",
            (email, generate_password_hash(password), name),
        ).fetchone()
        if result and pending:
            conn.execute("INSERT INTO account_security(user_id,pending_verification) VALUES (?,1)", (result["id"],))
        return result["id"] if result else None


@app.cli.command("create-user")
@click.option("--email", prompt=True)
@click.option("--name", prompt=True)
@click.password_option()
def provision_user(email, name, password):
    """Create an account from the restricted host console."""
    fields = auth_fields({"email": email, "password": password, "name": name}, needs_name=True)
    if fields is None:
        raise click.ClickException("Invalid fields. Use a valid email and a password of at least 12 characters.")
    user_id = create_user(*fields)
    if user_id is None:
        raise click.ClickException("Email already registered.")
    click.echo(f"Created user {user_id}.")


@app.route('/api/register', methods=['POST'])
def register():
    """Registra um novo usuário quando o ambiente permite."""
    if os.environ.get("EDITX_ALLOW_REGISTRATION") != "true":
        return jsonify({"error": "Registration is disabled"}), 403
    try:
        fields = auth_fields(request.get_json(silent=True), needs_name=True)
        if fields is None:
            return jsonify(error="Invalid registration fields"), 400
        email, password, name = fields
        if not allow_auth_attempt("register", email):
            return jsonify(error="Too many attempts"), 429

        if not account_email.enabled():
            return jsonify(error="Email service unavailable"), 503
        user_id = create_user(email, password, name, pending=True)
        if user_id:
            with closing(get_db_connection()) as conn, conn:
                token = account_email.issue(conn, user_id, "verify")
            try:
                account_email.deliver(email, "verify", token)
            except (OSError, ValueError, smtplib.SMTPException):
                app.logger.warning("Verification email delivery failed")
        return jsonify(verification_required=True), 202

    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """Autentica um usuário"""
    try:
        fields = auth_fields(request.get_json(silent=True))
        if fields is None:
            return jsonify(error="Invalid credentials format"), 400
        email, password, _ = fields
        if not allow_auth_attempt("login", email):
            return jsonify(error="Too many attempts"), 429

        # Buscar usuário no banco
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE email = ?', (email,)
        ).fetchone()
        conn.close()
        
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Email ou senha inválidos'}), 401
        
        # Criar token JWT
        pending, version = account_email.security(user["id"])
        if pending:
            return jsonify(error="Confirm your email before signing in"), 403
        access_token = create_access_token(identity=str(user["id"]), additional_claims={"session_version": version})
        
        return jsonify({
            'message': 'Login realizado com sucesso',
            'access_token': access_token,
            'user': {
                'id': user['id'],
                'email': user['email'],
                'name': user['name'],
                'plan': user['plan'],
                'is_general_admin': is_general_admin(user['id']),
                'avatar_url': user['avatar_url']
            }
        }), 200
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Retorna dados do usuário atual"""
    try:
        user_id = get_jwt_identity()
        
        conn = get_db_connection()
        user = conn.execute(
            'SELECT id, email, name, plan, avatar_url, created_at FROM users WHERE id = ?',
            (user_id,)
        ).fetchone()
        conn.close()
        
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        return jsonify({
            'user': {
                'id': user['id'],
                'email': user['email'],
                'name': user['name'],
                'plan': user['plan'],
                'is_general_admin': is_general_admin(user['id']),
                'avatar_url': user['avatar_url'],
                'created_at': user['created_at']
            }
        }), 200
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

# Rotas de Redes Sociais

@app.route('/api/social-accounts', methods=['GET'])
@jwt_required()
def get_social_accounts():
    """Lista todas as contas de redes sociais do usuário"""
    try:
        user_id = get_jwt_identity()
        
        conn = get_db_connection()
        accounts = conn.execute(
            '''SELECT id, platform, account_name, account_username, active, created_at 
               FROM social_accounts WHERE user_id = ? ORDER BY created_at DESC''',
            (user_id,)
        ).fetchall()
        conn.close()
        
        accounts_list = []
        for account in accounts:
            accounts_list.append({
                'id': account['id'],
                'platform': account['platform'],
                'account_name': account['account_name'],
                'account_username': account['account_username'],
                'active': bool(account['active']),
                'created_at': account['created_at']
            })
        
        return jsonify({'accounts': accounts_list}), 200
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/social-accounts', methods=['POST'])
@jwt_required()
def add_social_account():
    """Adiciona uma nova conta de rede social"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('platform') or not data.get('account_name'):
            return jsonify({'error': 'Plataforma e nome da conta são obrigatórios'}), 400
        
        conn = get_db_connection()
        cursor = conn.execute(
            '''INSERT INTO social_accounts (user_id, platform, account_name, account_username)
               VALUES (?, ?, ?, ?)''',
            (user_id, data['platform'], data['account_name'], data.get('account_username', ''))
        )
        account_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Conta adicionada com sucesso',
            'account_id': account_id
        }), 201
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/social-accounts/<int:account_id>', methods=['PUT'])
@jwt_required()
def update_social_account(account_id):
    """Atualiza uma conta de rede social"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        conn = get_db_connection()
        
        # Verificar se a conta pertence ao usuário
        account = conn.execute(
            'SELECT id FROM social_accounts WHERE id = ? AND user_id = ?',
            (account_id, user_id)
        ).fetchone()
        
        if not account:
            conn.close()
            return jsonify({'error': 'Conta não encontrada'}), 404
        
        # Atualizar conta
        conn.execute(
            '''UPDATE social_accounts 
               SET account_name = ?, account_username = ?, active = ?
               WHERE id = ? AND user_id = ?''',
            (
                data.get('account_name'),
                data.get('account_username', ''),
                data.get('active', True),
                account_id,
                user_id
            )
        )
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Conta atualizada com sucesso'}), 200
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/social-accounts/<int:account_id>', methods=['DELETE'])
@jwt_required()
def delete_social_account(account_id):
    """Remove uma conta de rede social"""
    try:
        user_id = get_jwt_identity()
        
        conn = get_db_connection()
        
        # Verificar se a conta pertence ao usuário
        result = conn.execute(
            'DELETE FROM social_accounts WHERE id = ? AND user_id = ?',
            (account_id, user_id)
        )
        
        if result.rowcount == 0:
            conn.close()
            return jsonify({'error': 'Conta não encontrada'}), 404
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Conta removida com sucesso'}), 200
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

# Rotas de Posts

@app.route('/api/posts', methods=['GET'])
@jwt_required()
def get_posts():
    """Lista todos os posts do usuário"""
    try:
        user_id = get_jwt_identity()
        
        conn = get_db_connection()
        posts = conn.execute(
            '''SELECT id, content, image_url, platforms, post_types, 
               scheduled_date, status, created_at, published_at
               FROM posts WHERE user_id = ? ORDER BY created_at DESC''',
            (user_id,)
        ).fetchall()
        conn.close()
        
        posts_list = []
        for post in posts:
            posts_list.append({
                'id': post['id'],
                'content': post['content'],
                'image_url': post['image_url'],
                'platforms': json.loads(post['platforms']),
                'post_types': json.loads(post['post_types']),
                'scheduled_date': post['scheduled_date'],
                'status': post['status'],
                'created_at': post['created_at'],
                'published_at': post['published_at']
            })
        
        return jsonify({'posts': posts_list}), 200
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/posts', methods=['POST'])
@jwt_required()
def create_post():
    """Cria um novo post agendado"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validações
        required_fields = ['content', 'platforms', 'post_types', 'scheduled_date']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} é obrigatório'}), 400
        
        conn = get_db_connection()
        cursor = conn.execute(
            '''INSERT INTO posts (user_id, content, image_url, platforms, post_types, scheduled_date)
               VALUES (?, ?, ?, ?, ?, ?)''',
            (
                user_id,
                data['content'],
                data.get('image_url'),
                json.dumps(data['platforms']),
                json.dumps(data['post_types']),
                data['scheduled_date']
            )
        )
        post_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Post agendado com sucesso',
            'post_id': post_id
        }), 201
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

# Rota de Dashboard

@app.route('/api/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    """Retorna dados do dashboard do usuário"""
    try:
        user_id = get_jwt_identity()
        
        conn = get_db_connection()
        
        # Contar posts agendados
        scheduled_posts = conn.execute(
            'SELECT COUNT(*) as count FROM posts WHERE user_id = ? AND status = "scheduled"',
            (user_id,)
        ).fetchone()['count']
        
        # Contar posts publicados
        published_posts = conn.execute(
            'SELECT COUNT(*) as count FROM posts WHERE user_id = ? AND status = "published"',
            (user_id,)
        ).fetchone()['count']
        
        # Contar redes conectadas
        connected_accounts = conn.execute(
            'SELECT COUNT(*) as count FROM social_accounts WHERE user_id = ? AND active = 1',
            (user_id,)
        ).fetchone()['count']
        
        # Posts recentes
        recent_posts = conn.execute(
            '''SELECT id, content, platforms, scheduled_date, status
               FROM posts WHERE user_id = ? 
               ORDER BY created_at DESC LIMIT 5''',
            (user_id,)
        ).fetchall()
        
        conn.close()
        
        recent_posts_list = []
        for post in recent_posts:
            recent_posts_list.append({
                'id': post['id'],
                'content': post['content'][:100] + '...' if len(post['content']) > 100 else post['content'],
                'platforms': json.loads(post['platforms']),
                'scheduled_date': post['scheduled_date'],
                'status': post['status']
            })
        
        return jsonify({
            'stats': {
                'scheduled_posts': scheduled_posts,
                'published_posts': published_posts,
                'connected_accounts': connected_accounts,
                'engagement': 2400  # Mock data
            },
            'recent_posts': recent_posts_list
        }), 200
        
    except Exception:
        app.logger.exception('EditX request failed')
        return jsonify({'error': 'Internal server error'}), 500

# Rota de teste
@app.route('/api/health', methods=['GET'])
def health_check():
    """Verifica se a API está funcionando"""
    conn = get_db_connection()
    try:
        conn.execute('SELECT 1 FROM users LIMIT 1').fetchone()
    finally:
        conn.close()
    return jsonify({'status': 'OK'}), 200

if __name__ == '__main__':
    init_database()
    app.run(host='127.0.0.1', port=3001)
