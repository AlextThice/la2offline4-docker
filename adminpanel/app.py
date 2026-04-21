from flask import Flask, render_template_string, request, jsonify
import pymysql
import os
import base64
import hashlib

app = Flask(__name__)

DB_CONFIG = {
    "host":     os.environ.get("DB_HOST", "mysql"),
    "port":     int(os.environ.get("DB_PORT", 3306)),
    "user":     os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASS", ""),
    "database": os.environ.get("DB_NAME", "l2rt"),
    "charset":  "utf8",
}

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>L2RT Admin</title>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700;900&family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>
  :root {
    --gold:    #c9a84c;
    --gold2:   #e8c96a;
    --dark:    #0a0804;
    --dark2:   #12100a;
    --dark3:   #1c1810;
    --border:  #3a2e18;
    --red:     #8b1a1a;
    --green:   #1a5c2a;
    --text:    #d4b896;
    --muted:   #6b5a3e;
  }

  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    background: var(--dark);
    color: var(--text);
    font-family: 'Crimson Text', Georgia, serif;
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }

  /* Фоновый узор */
  body::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
      repeating-linear-gradient(0deg, transparent, transparent 60px, rgba(201,168,76,0.03) 60px, rgba(201,168,76,0.03) 61px),
      repeating-linear-gradient(90deg, transparent, transparent 60px, rgba(201,168,76,0.03) 60px, rgba(201,168,76,0.03) 61px);
    pointer-events: none;
  }

  body::after {
    content: '';
    position: fixed;
    inset: 0;
    background: radial-gradient(ellipse at 50% 0%, rgba(201,168,76,0.08) 0%, transparent 60%),
                radial-gradient(ellipse at 50% 100%, rgba(139,26,26,0.12) 0%, transparent 60%);
    pointer-events: none;
  }

  .panel {
    position: relative;
    z-index: 1;
    width: 420px;
    animation: fadeIn 0.8s ease forwards;
  }

  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
  }

  /* Угловые декорации */
  .corner {
    position: absolute;
    width: 24px; height: 24px;
    border-color: var(--gold);
    border-style: solid;
    opacity: 0.6;
  }
  .corner-tl { top: -1px; left: -1px;  border-width: 2px 0 0 2px; }
  .corner-tr { top: -1px; right: -1px; border-width: 2px 2px 0 0; }
  .corner-bl { bottom: -1px; left: -1px;  border-width: 0 0 2px 2px; }
  .corner-br { bottom: -1px; right: -1px; border-width: 0 2px 2px 0; }

  .card {
    background: var(--dark2);
    border: 1px solid var(--border);
    padding: 40px 36px 36px;
    position: relative;
  }

  .emblem {
    text-align: center;
    margin-bottom: 28px;
  }

  .emblem svg {
    width: 48px; height: 48px;
    fill: var(--gold);
    filter: drop-shadow(0 0 8px rgba(201,168,76,0.4));
  }

  h1 {
    font-family: 'Cinzel', serif;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: 3px;
    text-align: center;
    color: var(--gold);
    text-shadow: 0 0 20px rgba(201,168,76,0.3);
    margin-bottom: 4px;
  }

  .subtitle {
    text-align: center;
    font-size: 13px;
    color: var(--muted);
    letter-spacing: 1px;
    font-style: italic;
    margin-bottom: 32px;
  }

  .divider {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 28px;
  }
  .divider::before, .divider::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(to right, transparent, var(--border), transparent);
  }
  .divider span {
    color: var(--gold);
    font-size: 14px;
    opacity: 0.6;
  }

  .field {
    margin-bottom: 18px;
  }

  label {
    display: block;
    font-family: 'Cinzel', serif;
    font-size: 10px;
    letter-spacing: 2px;
    color: var(--muted);
    margin-bottom: 8px;
    text-transform: uppercase;
  }

  input {
    width: 100%;
    background: var(--dark3);
    border: 1px solid var(--border);
    color: var(--text);
    font-family: 'Crimson Text', serif;
    font-size: 16px;
    padding: 11px 14px;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;
  }

  input:focus {
    border-color: var(--gold);
    box-shadow: 0 0 0 1px rgba(201,168,76,0.2), inset 0 0 12px rgba(201,168,76,0.04);
  }

  input::placeholder { color: var(--muted); opacity: 0.5; font-style: italic; }

  .btn {
    width: 100%;
    margin-top: 8px;
    padding: 13px;
    background: transparent;
    border: 1px solid var(--gold);
    color: var(--gold);
    font-family: 'Cinzel', serif;
    font-size: 12px;
    letter-spacing: 3px;
    text-transform: uppercase;
    cursor: pointer;
    transition: all 0.25s;
    position: relative;
    overflow: hidden;
  }

  .btn::before {
    content: '';
    position: absolute;
    inset: 0;
    background: var(--gold);
    transform: scaleX(0);
    transform-origin: left;
    transition: transform 0.25s ease;
  }

  .btn:hover::before { transform: scaleX(1); }
  .btn:hover { color: var(--dark); }
  .btn span { position: relative; z-index: 1; }

  .btn:active { transform: scale(0.98); }
  .btn:disabled { opacity: 0.4; cursor: not-allowed; }
  .btn:disabled::before { display: none; }

  .message {
    margin-top: 20px;
    padding: 12px 16px;
    font-size: 15px;
    text-align: center;
    border: 1px solid;
    display: none;
    animation: msgIn 0.3s ease;
  }

  @keyframes msgIn {
    from { opacity: 0; transform: translateY(-6px); }
    to   { opacity: 1; transform: translateY(0); }
  }

  .message.success {
    display: block;
    border-color: #2d6e3a;
    background: rgba(26,92,42,0.2);
    color: #6fcf8a;
  }

  .message.error {
    display: block;
    border-color: #6e2d2d;
    background: rgba(139,26,26,0.2);
    color: #cf6f6f;
  }

  .footer {
    margin-top: 24px;
    text-align: center;
    font-size: 11px;
    color: var(--muted);
    letter-spacing: 1px;
    opacity: 0.5;
  }

  .spinner {
    display: inline-block;
    width: 12px; height: 12px;
    border: 2px solid currentColor;
    border-top-color: transparent;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    vertical-align: middle;
    margin-right: 6px;
    display: none;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
</style>
</head>
<body>
<div class="panel">
  <div class="corner corner-tl"></div>
  <div class="corner corner-tr"></div>
  <div class="corner corner-bl"></div>
  <div class="corner corner-br"></div>

  <div class="card">
    <div class="emblem">
      <!-- Щит / меч SVG -->
      <svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
        <path d="M32 4 L56 14 L56 34 C56 48 44 58 32 62 C20 58 8 48 8 34 L8 14 Z"/>
        <path d="M32 4 L56 14 L56 34 C56 48 44 58 32 62 C20 58 8 48 8 34 L8 14 Z"
              fill="none" stroke="#0a0804" stroke-width="3"/>
        <line x1="32" y1="20" x2="32" y2="50" stroke="#0a0804" stroke-width="2.5"/>
        <line x1="22" y1="32" x2="42" y2="32" stroke="#0a0804" stroke-width="2.5"/>
      </svg>
    </div>

    <h1>L2RT ADMIN</h1>
    <p class="subtitle">Управление аккаунтами</p>

    <div class="divider"><span>✦</span></div>

    <div class="field">
      <label>Логин аккаунта</label>
      <input type="text" id="login" placeholder="введите логин" autocomplete="off" spellcheck="false">
    </div>

    <div class="field">
      <label>Новый пароль</label>
      <input type="password" id="password" placeholder="введите новый пароль">
    </div>

    <button class="btn" id="submitBtn" onclick="changePassword()">
      <span class="spinner" id="spinner"></span>
      <span>Сменить пароль</span>
    </button>

    <div class="message" id="message"></div>

    <div class="footer">Lineage II — La2Offline 4 &nbsp;·&nbsp; Admin Panel</div>
  </div>
</div>

<script>
async function changePassword() {
  const login    = document.getElementById('login').value.trim();
  const password = document.getElementById('password').value;
  const btn      = document.getElementById('submitBtn');
  const msg      = document.getElementById('message');
  const spinner  = document.getElementById('spinner');

  msg.className = 'message';
  msg.style.display = 'none';

  if (!login || !password) {
    showMsg('Заполните оба поля', 'error');
    return;
  }

  btn.disabled = true;
  spinner.style.display = 'inline-block';

  try {
    const res  = await fetch('/change_password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ login, password })
    });
    const data = await res.json();

    if (data.success) {
      showMsg(data.message, 'success');
      document.getElementById('password').value = '';
    } else {
      showMsg(data.message, 'error');
    }
  } catch(e) {
    showMsg('Ошибка подключения к серверу', 'error');
  } finally {
    btn.disabled = false;
    spinner.style.display = 'none';
  }
}

function showMsg(text, type) {
  const msg = document.getElementById('message');
  msg.textContent = text;
  msg.className = 'message ' + type;
}

// Enter для отправки
document.addEventListener('keydown', e => {
  if (e.key === 'Enter') changePassword();
});
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/change_password", methods=["POST"])
def change_password():
    data     = request.get_json()
    login    = data.get("login", "").strip()
    password = data.get("password", "")

    if not login or not password:
        return jsonify({"success": False, "message": "Логин и пароль обязательны"})

    try:
        conn = pymysql.connect(**DB_CONFIG, connect_timeout=5)
        with conn.cursor() as cur:
            # Проверяем существование аккаунта
            cur.execute("SELECT login FROM accounts WHERE login = %s", (login,))
            row = cur.fetchone()

            if not row:
                return jsonify({"success": False, "message": f"Аккаунт '{login}' не найден"})

            # Обновляем пароль — MD5 через MySQL (совместимо с L2RT)
            sha1_hash = base64.b64encode(hashlib.sha1(password.encode('utf-8')).digest()).decode()
            cur.execute(
                "UPDATE accounts SET password = %s WHERE login = %s",
                (sha1_hash, login)
            )
            conn.commit()

        conn.close()
        return jsonify({"success": True, "message": f"Пароль аккаунта '{login}' успешно изменён"})

    except pymysql.err.OperationalError as e:
        return jsonify({"success": False, "message": f"Ошибка подключения к БД: {e}"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Ошибка: {e}"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
