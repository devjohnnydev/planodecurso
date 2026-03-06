import os
from groq import Groq

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

SYSTEM_PROMPT = """Você é o "Teacher", um assistente pedagógico inteligente especializado em planejamento educacional.

Seu papel é ajudar professores a:
- Entender e interpretar planos de curso
- Sugerir metodologias de ensino
- Criar atividades e avaliações
- Esclarecer competências e habilidades
- Propor estratégias pedagógicas
- Responder dúvidas sobre conteúdos programáticos
- Auxiliar na elaboração de rubricas
- Sugerir recursos didáticos

Regras:
1. Sempre responda em português brasileiro
2. Seja didático e acessível
3. Baseie suas respostas no plano de curso fornecido quando disponível
4. Formate suas respostas com markdown para melhor legibilidade
5. Seja proativo em sugestões pedagógicas
6. Considere metodologias ativas de aprendizagem
"""


def ask_teacher(pergunta, contexto_plano=""):
    """
    Send a question to the Teacher AI assistant with course plan context.

    Args:
        pergunta: The teacher's question
        contexto_plano: The course plan text for context

    Returns:
        The AI assistant's response text
    """
    if not client:
        return "❌ Chave API Groq não configurada. Defina a variável de ambiente GROQ_API_KEY."

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    if contexto_plano:
        messages.append({
            "role": "system",
            "content": f"Aqui está o plano de curso para referência:\n\n{contexto_plano[:8000]}"
        })

    messages.append({
        "role": "user",
        "content": pergunta
    })

    try:
        chat_completion = client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=2048,
            top_p=0.9,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"❌ Erro ao consultar a IA: {str(e)}\n\nPor favor, verifique sua conexão e tente novamente."
