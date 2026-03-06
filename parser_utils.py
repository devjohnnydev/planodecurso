import re
from PyPDF2 import PdfReader
from docx import Document


def parse_pdf(filepath):
    """Extract text from a PDF file."""
    try:
        reader = PdfReader(filepath)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        print(f"Erro ao ler PDF: {e}")
        return ""


def parse_docx(filepath):
    """Extract text from a DOCX file."""
    try:
        doc = Document(filepath)
        text = ""
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    text += row_text + "\n"
        return text.strip()
    except Exception as e:
        print(f"Erro ao ler DOCX: {e}")
        return ""


def parse_file(filepath):
    """Parse a file based on its extension."""
    filepath_lower = filepath.lower()
    if filepath_lower.endswith('.pdf'):
        return parse_pdf(filepath)
    elif filepath_lower.endswith('.docx'):
        return parse_docx(filepath)
    elif filepath_lower.endswith('.txt'):
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read().strip()
    else:
        return ""


def extract_topics(text):
    """
    Extract topics/themes from the course plan text.
    Looks for numbered items, bullet points, and common section headers.
    """
    topics = []
    lines = text.split('\n')

    # Patterns that indicate topic lines
    topic_patterns = [
        r'^\s*\d+[\.\)]\s*(.+)',           # 1. Topic or 1) Topic
        r'^\s*[•\-\*]\s*(.+)',              # • Topic or - Topic
        r'^\s*[IVXLC]+[\.\)]\s*(.+)',       # I. Topic (Roman numerals)
        r'^\s*[a-z][\.\)]\s*(.+)',          # a. Topic
    ]

    # Section headers that indicate content areas
    content_headers = [
        'ementa', 'conteúdo', 'conteudo', 'programa', 'temas',
        'unidade', 'módulo', 'modulo', 'tópico', 'topico',
        'assunto', 'matéria', 'materia', 'aula'
    ]

    in_content_section = False

    for line in lines:
        line_stripped = line.strip()
        if not line_stripped:
            continue

        # Check if this line is a content section header
        line_lower = line_stripped.lower()
        if any(header in line_lower for header in content_headers):
            in_content_section = True
            continue

        # Check for section break (new non-content header)
        if in_content_section and line_stripped.isupper() and len(line_stripped) > 5:
            # Might be a new section header
            if not any(header in line_lower for header in content_headers):
                in_content_section = False
                continue

        # Extract topics from numbered/bulleted lines
        for pattern in topic_patterns:
            match = re.match(pattern, line_stripped)
            if match:
                topic = match.group(1).strip()
                # Filter out very short or very long items
                if 3 < len(topic) < 300:
                    topics.append(topic)
                break

    # If no topics found with patterns, try splitting by sentences
    if not topics:
        # Try to find content between common section markers
        sections = re.split(r'\n(?=[A-ZÁÉÍÓÚÂÊÎÔÛÃÕÇ]{3,})', text)
        for section in sections:
            section_lower = section.lower()
            if any(header in section_lower for header in content_headers):
                lines_in_section = section.split('\n')[1:]  # Skip header
                for line in lines_in_section:
                    line = line.strip()
                    if line and 5 < len(line) < 300 and not line.isupper():
                        topics.append(line)

    # If still nothing, split text into reasonable chunks
    if not topics:
        sentences = re.split(r'[.;]\s*', text)
        for s in sentences:
            s = s.strip()
            if 10 < len(s) < 200:
                topics.append(s)
                if len(topics) >= 20:
                    break

    # Clean and deduplicate
    cleaned_topics = []
    seen = set()
    for topic in topics:
        # Remove leading numbers, bullets, etc.
        topic = re.sub(r'^[\d\.\)\-\*•\s]+', '', topic).strip()
        topic = re.sub(r'^[IVXLC]+[\.\)]\s*', '', topic).strip()
        if topic and topic.lower() not in seen and len(topic) > 3:
            seen.add(topic.lower())
            cleaned_topics.append(topic)

    return cleaned_topics if cleaned_topics else ["Conteúdo a ser definido"]


def extract_competencies(text):
    """
    Extract competencies from the course plan text.
    Looks for sections about competências, habilidades, objetivos.
    """
    competencies = []
    lines = text.split('\n')

    competency_headers = [
        'competência', 'competencia', 'competências', 'competencias',
        'habilidade', 'habilidades', 'objetivo', 'objetivos',
        'capacidade', 'capacidades', 'resultado', 'resultados',
        'perfil profissional', 'perfil de conclusão'
    ]

    in_competency_section = False

    for line in lines:
        line_stripped = line.strip()
        if not line_stripped:
            continue

        line_lower = line_stripped.lower()

        # Check if we're entering a competency section
        if any(header in line_lower for header in competency_headers):
            in_competency_section = True
            # The header line itself might contain a competency
            if len(line_stripped) > 50:
                competencies.append(line_stripped)
            continue

        if in_competency_section:
            # Stop at next major section
            if line_stripped.isupper() and len(line_stripped) > 5:
                if not any(h in line_lower for h in competency_headers):
                    in_competency_section = False
                    continue

            # Extract competency text
            cleaned = re.sub(r'^[\d\.\)\-\*•\s]+', '', line_stripped).strip()
            if cleaned and len(cleaned) > 10:
                competencies.append(cleaned)

    # If nothing found from sections, try generic extraction
    if not competencies:
        for line in lines:
            line_lower = line.strip().lower()
            if any(kw in line_lower for kw in ['capaz de', 'ser capaz', 'desenvolver', 'compreender',
                                                  'analisar', 'aplicar', 'avaliar', 'criar',
                                                  'identificar', 'reconhecer', 'elaborar']):
                cleaned = line.strip()
                cleaned = re.sub(r'^[\d\.\)\-\*•\s]+', '', cleaned).strip()
                if cleaned and len(cleaned) > 10:
                    competencies.append(cleaned)

    return competencies if competencies else [
        "Compreender os fundamentos da disciplina",
        "Aplicar os conceitos teóricos na prática",
        "Desenvolver habilidades técnicas específicas",
        "Trabalhar de forma colaborativa em equipe",
        "Resolver problemas de forma crítica e criativa"
    ]


def generate_activities(topics):
    """
    Generate activities for each topic/lesson.
    Returns a list of dicts with titulo, descricao, tipo.
    """
    activity_types = [
        ('exercício', 'Exercício Prático'),
        ('pesquisa', 'Pesquisa Dirigida'),
        ('discussão', 'Discussão em Grupo'),
        ('projeto', 'Mini-Projeto'),
        ('estudo_caso', 'Estudo de Caso'),
    ]

    activities = []
    for i, topic in enumerate(topics):
        tipo, tipo_label = activity_types[i % len(activity_types)]
        activity = {
            'titulo': f'{tipo_label}: {topic[:80]}',
            'descricao': _generate_activity_description(topic, tipo),
            'tipo': tipo
        }
        activities.append(activity)

    return activities


def _generate_activity_description(topic, tipo):
    """Generate a descriptive activity text based on the topic and type."""
    templates = {
        'exercício': (
            f"**Atividade Prática — {topic}**\n\n"
            f"1. Revise os conceitos apresentados na aula sobre '{topic}'.\n"
            f"2. Resolva os exercícios propostos aplicando os conceitos aprendidos.\n"
            f"3. Documente suas respostas e dúvidas para discussão na próxima aula.\n"
            f"4. Prazo de entrega: próxima aula."
        ),
        'pesquisa': (
            f"**Pesquisa Dirigida — {topic}**\n\n"
            f"1. Pesquise sobre '{topic}' em pelo menos 3 fontes confiáveis.\n"
            f"2. Elabore um resumo de 1 página com os principais pontos.\n"
            f"3. Inclua referências bibliográficas.\n"
            f"4. Prepare-se para apresentar suas descobertas na próxima aula."
        ),
        'discussão': (
            f"**Discussão em Grupo — {topic}**\n\n"
            f"1. Forme grupos de 3-4 alunos.\n"
            f"2. Discutam sobre '{topic}' considerando aplicações práticas.\n"
            f"3. Cada grupo deve preparar 3 perguntas sobre o tema.\n"
            f"4. Apresentem as conclusões do grupo para a turma."
        ),
        'projeto': (
            f"**Mini-Projeto — {topic}**\n\n"
            f"1. Desenvolva um mini-projeto prático sobre '{topic}'.\n"
            f"2. O projeto deve demonstrar a aplicação dos conceitos aprendidos.\n"
            f"3. Documente o processo de desenvolvimento.\n"
            f"4. Entregue o projeto finalizado com relatório na data estipulada."
        ),
        'estudo_caso': (
            f"**Estudo de Caso — {topic}**\n\n"
            f"1. Analise o caso prático apresentado sobre '{topic}'.\n"
            f"2. Identifique os problemas e proponha soluções.\n"
            f"3. Justifique suas escolhas com base nos conceitos da aula.\n"
            f"4. Elabore um parecer técnico de até 2 páginas."
        )
    }
    return templates.get(tipo, templates['exercício'])


def generate_rubrics(competency_text):
    """
    Generate rubrics for a given competency.
    Returns a list of dicts with nivel and descricao_nivel.
    """
    comp_short = competency_text[:80] if len(competency_text) > 80 else competency_text

    return [
        {
            'nivel': 'Insuficiente',
            'descricao_nivel': f'Não demonstra compreensão dos conceitos relacionados a: {comp_short}. '
                               f'Necessita de reforço significativo nos fundamentos.'
        },
        {
            'nivel': 'Regular',
            'descricao_nivel': f'Demonstra compreensão parcial dos conceitos de: {comp_short}. '
                               f'Consegue aplicar em situações simples, mas apresenta dificuldades em cenários complexos.'
        },
        {
            'nivel': 'Bom',
            'descricao_nivel': f'Demonstra boa compreensão dos conceitos de: {comp_short}. '
                               f'Aplica corretamente na maioria das situações e consegue fazer conexões com outros temas.'
        },
        {
            'nivel': 'Excelente',
            'descricao_nivel': f'Demonstra domínio completo dos conceitos de: {comp_short}. '
                               f'Aplica com autonomia, propõe soluções criativas e auxilia colegas no aprendizado.'
        }
    ]
