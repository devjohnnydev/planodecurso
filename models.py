from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class PlanoCurso(db.Model):
    __tablename__ = 'plano_curso'
    id = db.Column(db.Integer, primary_key=True)
    nome_arquivo = db.Column(db.String(255), nullable=False)
    conteudo_texto = db.Column(db.Text, nullable=False)
    data_upload = db.Column(db.DateTime, default=datetime.utcnow)
    disciplinas = db.relationship('Disciplina', backref='plano', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<PlanoCurso {self.nome_arquivo}>'


class Disciplina(db.Model):
    __tablename__ = 'disciplina'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    professor = db.Column(db.String(200), nullable=False)
    dia_semana = db.Column(db.String(20), nullable=False)  # Ex: "Segunda", "Terça"
    horario_inicio = db.Column(db.String(10), nullable=False)  # Ex: "08:00"
    horario_fim = db.Column(db.String(10), nullable=False)  # Ex: "10:00"
    carga_horaria = db.Column(db.Integer, default=0)
    plano_id = db.Column(db.Integer, db.ForeignKey('plano_curso.id'), nullable=False)
    aulas = db.relationship('Aula', backref='disciplina', lazy=True, cascade='all, delete-orphan',
                            order_by='Aula.numero')
    competencias = db.relationship('Competencia', backref='disciplina', lazy=True, cascade='all, delete-orphan')

    @property
    def total_aulas(self):
        return len(self.aulas)

    @property
    def aulas_lecionadas(self):
        return len([a for a in self.aulas if a.status == 'lecionada'])

    @property
    def progresso(self):
        if self.total_aulas == 0:
            return 0
        return round((self.aulas_lecionadas / self.total_aulas) * 100)

    def __repr__(self):
        return f'<Disciplina {self.nome}>'


class Aula(db.Model):
    __tablename__ = 'aula'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, nullable=False)
    tema = db.Column(db.String(500), nullable=False)
    data_aula = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='planejada')  # planejada | lecionada
    disciplina_id = db.Column(db.Integer, db.ForeignKey('disciplina.id'), nullable=False)
    atividade = db.relationship('Atividade', backref='aula', uselist=False, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Aula {self.numero}: {self.tema}>'


class Atividade(db.Model):
    __tablename__ = 'atividade'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(300), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    tipo = db.Column(db.String(50), default='exercício')  # exercício, pesquisa, projeto, discussão
    aula_id = db.Column(db.Integer, db.ForeignKey('aula.id'), nullable=False)

    def __repr__(self):
        return f'<Atividade {self.titulo}>'


class Competencia(db.Model):
    __tablename__ = 'competencia'
    id = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.Text, nullable=False)
    categoria = db.Column(db.String(100), default='Geral')
    adquirida = db.Column(db.Boolean, default=False)
    disciplina_id = db.Column(db.Integer, db.ForeignKey('disciplina.id'), nullable=False)
    rubricas = db.relationship('Rubrica', backref='competencia', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Competencia {self.descricao[:50]}>'


class Rubrica(db.Model):
    __tablename__ = 'rubrica'
    id = db.Column(db.Integer, primary_key=True)
    competencia_id = db.Column(db.Integer, db.ForeignKey('competencia.id'), nullable=False)
    nivel = db.Column(db.String(20), nullable=False)  # Insuficiente, Regular, Bom, Excelente
    descricao_nivel = db.Column(db.Text, nullable=False)

    def __repr__(self):
        return f'<Rubrica {self.nivel}>'
