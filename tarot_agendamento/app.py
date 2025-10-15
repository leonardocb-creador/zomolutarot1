from datetime import datetime, time
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta'  # Troque por uma chave segura

# Simulação de banco de dados na memória
agendamentos = []

# Usuário admin fixo
ADMIN_USER = 'admin'
ADMIN_PASS = 'senha123'

# Horários disponíveis para agendamento (exemplo: das 10h às 18h, a cada 1h)
HORARIOS_POSSIVEIS = [time(h, 0) for h in range(10, 18)]


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('Por favor, faça login primeiro.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    # Data para agendamento (hoje em diante)
    hoje = datetime.now().date()

    # Filtra horários já agendados para hoje (ou pode ser para outras datas também)
    data_str = request.args.get('data', hoje.strftime('%Y-%m-%d'))
    data_agendamento = datetime.strptime(data_str, '%Y-%m-%d').date()

    horarios_agendados = [a['horario'] for a in agendamentos if a['data'] == data_agendamento]

    # Sugere horários disponíveis removendo os já agendados
    horarios_disponiveis = [h for h in HORARIOS_POSSIVEIS if h not in horarios_agendados]

    return render_template('index.html', data=data_agendamento, horarios=horarios_disponiveis)


@app.route('/agendar', methods=['POST'])
def agendar():
    nome = request.form.get('nome')
    email = request.form.get('email')
    data_str = request.form.get('data')
    horario_str = request.form.get('horario')

    if not all([nome, email, data_str, horario_str]):
        flash('Por favor, preencha todos os campos.', 'danger')
        return redirect(url_for('index'))

    data = datetime.strptime(data_str, '%Y-%m-%d').date()
    horario = datetime.strptime(horario_str, '%H:%M:%S').time()

    # Verifica se horário já está agendado
    for ag in agendamentos:
        if ag['data'] == data and ag['horario'] == horario:
            flash('Horário já agendado, escolha outro.', 'danger')
            return redirect(url_for('index'))

    agendamentos.append({
        'nome': nome,
        'email': email,
        'data': data,
        'horario': horario,
        'mensagem': ''
    })

    flash('Agendamento realizado com sucesso!', 'success')
    return redirect(url_for('index'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form.get('username')
        pwd = request.form.get('password')

        if user == ADMIN_USER and pwd == ADMIN_PASS:
            session['logged_in'] = True
            flash('Login realizado com sucesso.', 'success')
            return redirect(url_for('admin'))
        else:
            flash('Usuário ou senha incorretos.', 'danger')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    session.pop('logged_in', None)
    flash('Você saiu da sessão.', 'info')
    return redirect(url_for('login'))


@app.route('/admin', methods=['GET', 'POST'])
@login_required
def admin():
    if request.method == 'POST':
        # Enviar mensagem para o cliente (simulado, só salva no agendamento)
        idx = int(request.form.get('agendamento_id'))
        mensagem = request.form.get('mensagem')

        if 0 <= idx < len(agendamentos):
            agendamentos[idx]['mensagem'] = mensagem
            flash(f'Mensagem enviada para {agendamentos[idx]["nome"]}.', 'success')

    return render_template('admin.html', agendamentos=agendamentos)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
