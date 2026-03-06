import os
from datetime import datetime, timedelta, date
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
from models import db, PlanoCurso, Disciplina, Aula, Atividade, Competencia, Rubrica
from parser_utils import parse_file, extract_topics, extract_competencies, generate_activities, generate_rubrics
from ai_assistant import ask_teacher

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cronograma-secret-key-2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cronograma.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

db.init_app(app)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ─── ROUTES ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    """Dashboard principal com todas as disciplinas e progresso."""
    disciplinas = Disciplina.query.all()
    planos = PlanoCurso.query.order_by(PlanoCurso.data_upload.desc()).all()
    return render_template('index.html', disciplinas=disciplinas, planos=planos)


@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Upload e parsing do plano de curso."""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Nenhum arquivo selecionado.', 'error')
            return redirect(request.url)

        file = request.files['file']
        if file.filename == '':
            flash('Nenhum arquivo selecionado.', 'error')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to prevent overwriting
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Parse the file
            texto = parse_file(filepath)
            if not texto:
                flash('Não foi possível extrair texto do arquivo. Verifique o formato.', 'error')
                return redirect(request.url)

            # Save to database
            plano = PlanoCurso(
                nome_arquivo=file.filename,
                conteudo_texto=texto
            )
            db.session.add(plano)
            db.session.commit()

            flash(f'Plano de curso "{file.filename}" enviado com sucesso!', 'success')
            return redirect(url_for('config', plano_id=plano.id))
        else:
            flash('Formato de arquivo não suportado. Use PDF, DOCX ou TXT.', 'error')
            return redirect(request.url)

    return render_template('upload.html')


@app.route('/config/<int:plano_id>', methods=['GET', 'POST'])
def config(plano_id):
    """Configurar disciplina, professor, dia da semana, horários."""
    plano = PlanoCurso.query.get_or_404(plano_id)

    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        professor = request.form.get('professor', '').strip()
        dia_semana = request.form.get('dia_semana', '').strip()
        horario_inicio = request.form.get('horario_inicio', '').strip()
        horario_fim = request.form.get('horario_fim', '').strip()
        carga_horaria = request.form.get('carga_horaria', '0')
        data_inicio = request.form.get('data_inicio', '').strip()

        if not all([nome, professor, dia_semana, horario_inicio, horario_fim]):
            flash('Todos os campos são obrigatórios.', 'error')
            return redirect(request.url)

        # Create discipline
        disciplina = Disciplina(
            nome=nome,
            professor=professor,
            dia_semana=dia_semana,
            horario_inicio=horario_inicio,
            horario_fim=horario_fim,
            carga_horaria=int(carga_horaria) if carga_horaria else 0,
            plano_id=plano.id
        )
        db.session.add(disciplina)
        db.session.flush()  # Get disciplina.id

        # Extract topics and generate cronogram
        topics = extract_topics(plano.conteudo_texto)

        # Calculate dates for each lesson
        day_map = {
            'Segunda': 0, 'Terça': 1, 'Quarta': 2,
            'Quinta': 3, 'Sexta': 4, 'Sábado': 5, 'Domingo': 6
        }
        target_day = day_map.get(dia_semana, 0)

        if data_inicio:
            start_date = datetime.strptime(data_inicio, '%Y-%m-%d').date()
        else:
            start_date = date.today()

        # Find the first occurrence of the target day
        days_until_target = (target_day - start_date.weekday()) % 7
        if days_until_target == 0 and start_date <= date.today():
            days_until_target = 7
        current_date = start_date + timedelta(days=days_until_target)

        # Create lessons and activities
        activities = generate_activities(topics)
        for i, (topic, activity_data) in enumerate(zip(topics, activities)):
            aula = Aula(
                numero=i + 1,
                tema=topic,
                data_aula=current_date,
                status='planejada',
                disciplina_id=disciplina.id
            )
            db.session.add(aula)
            db.session.flush()

            atividade = Atividade(
                titulo=activity_data['titulo'],
                descricao=activity_data['descricao'],
                tipo=activity_data['tipo'],
                aula_id=aula.id
            )
            db.session.add(atividade)

            current_date += timedelta(weeks=1)

        # Extract competencies and generate rubrics
        competencies = extract_competencies(plano.conteudo_texto)
        for comp_text in competencies:
            competencia = Competencia(
                descricao=comp_text,
                categoria='Plano de Curso',
                disciplina_id=disciplina.id
            )
            db.session.add(competencia)
            db.session.flush()

            rubrics = generate_rubrics(comp_text)
            for rubric in rubrics:
                rubrica = Rubrica(
                    competencia_id=competencia.id,
                    nivel=rubric['nivel'],
                    descricao_nivel=rubric['descricao_nivel']
                )
                db.session.add(rubrica)

        db.session.commit()
        flash(f'Disciplina "{nome}" configurada com sucesso! Cronograma gerado com {len(topics)} aulas.', 'success')
        return redirect(url_for('cronograma', disciplina_id=disciplina.id))

    # Preview extracted content
    preview_topics = extract_topics(plano.conteudo_texto)[:10]
    preview_competencies = extract_competencies(plano.conteudo_texto)[:5]

    return render_template('config.html', plano=plano,
                           preview_topics=preview_topics,
                           preview_competencies=preview_competencies)


@app.route('/cronograma/<int:disciplina_id>')
def cronograma(disciplina_id):
    """Visualizar cronograma da disciplina."""
    disciplina = Disciplina.query.get_or_404(disciplina_id)
    return render_template('cronograma.html', disciplina=disciplina)


@app.route('/aula/<int:aula_id>/toggle', methods=['POST'])
def toggle_aula(aula_id):
    """Toggle status da aula: planejada <-> lecionada."""
    aula = Aula.query.get_or_404(aula_id)
    aula.status = 'lecionada' if aula.status == 'planejada' else 'planejada'
    db.session.commit()

    disciplina = aula.disciplina
    return jsonify({
        'status': aula.status,
        'progresso': disciplina.progresso,
        'aulas_lecionadas': disciplina.aulas_lecionadas,
        'total_aulas': disciplina.total_aulas
    })


@app.route('/aula/<int:aula_id>')
def aula_detail(aula_id):
    """Detalhes da aula com atividade."""
    aula = Aula.query.get_or_404(aula_id)
    return render_template('aula_detail.html', aula=aula)


@app.route('/competencias/<int:disciplina_id>')
def competencias(disciplina_id):
    """Competências e rubricas da disciplina."""
    disciplina = Disciplina.query.get_or_404(disciplina_id)
    return render_template('competencias.html', disciplina=disciplina)


@app.route('/competencia/<int:comp_id>/toggle', methods=['POST'])
def toggle_competencia(comp_id):
    """Toggle competência adquirida."""
    comp = Competencia.query.get_or_404(comp_id)
    comp.adquirida = not comp.adquirida
    db.session.commit()
    return jsonify({'adquirida': comp.adquirida})


@app.route('/chat/<int:plano_id>')
def chat(plano_id):
    """Interface do chat Teacher IA."""
    plano = PlanoCurso.query.get_or_404(plano_id)
    return render_template('chat.html', plano=plano)


@app.route('/api/chat', methods=['POST'])
def api_chat():
    """API endpoint para chat com IA Teacher."""
    data = request.get_json()
    pergunta = data.get('pergunta', '')
    plano_id = data.get('plano_id')

    if not pergunta:
        return jsonify({'error': 'Pergunta não informada'}), 400

    contexto = ""
    if plano_id:
        plano = PlanoCurso.query.get(plano_id)
        if plano:
            contexto = plano.conteudo_texto

    resposta = ask_teacher(pergunta, contexto)
    return jsonify({'resposta': resposta})


@app.route('/plano/<int:plano_id>/delete', methods=['POST'])
def delete_plano(plano_id):
    """Deletar plano de curso e tudo relacionado."""
    plano = PlanoCurso.query.get_or_404(plano_id)
    db.session.delete(plano)
    db.session.commit()
    flash('Plano de curso removido com sucesso.', 'success')
    return redirect(url_for('index'))


@app.route('/disciplina/<int:disciplina_id>/delete', methods=['POST'])
def delete_disciplina(disciplina_id):
    """Deletar disciplina."""
    disciplina = Disciplina.query.get_or_404(disciplina_id)
    plano_id = disciplina.plano_id
    db.session.delete(disciplina)
    db.session.commit()
    flash('Disciplina removida com sucesso.', 'success')
    return redirect(url_for('index'))


# ─── APP STARTUP ───────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
