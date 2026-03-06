# 📚 CronoAula — Sistema de Cronograma de Aulas

Sistema web inteligente para gestão de cronogramas de aulas com IA integrada.

## ✨ Funcionalidades

- 📤 **Upload de Plano de Curso** (PDF, DOCX, TXT)
- ⚙️ **Configuração** de disciplina, professor, dia da semana e horário
- 📅 **Geração automática de cronograma** com distribuição de aulas
- 📝 **Atividades pós-aula** geradas automaticamente para cada tema
- 🎯 **Competências e Rubricas** extraídas do plano de curso (4 níveis)
- 📊 **Barra de progresso** animada (aulas lecionadas vs. total)
- 🤖 **Teacher IA** — Assistente pedagógico com Groq (llama-3.3-70b)
- 🌙 **UI Premium** dark theme com glassmorphism

## 🚀 Como usar

```bash
pip install -r requirements.txt
python app.py
```

Acesse `http://localhost:5000`

## 🛠️ Tecnologias

- Python / Flask
- SQLAlchemy + SQLite
- Groq AI (llama-3.3-70b-versatile)
- PyPDF2 / python-docx
- HTML5, CSS3, JavaScript
