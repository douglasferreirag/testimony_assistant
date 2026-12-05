import json

from django.conf import settings

from google import genai
from google.genai import types


def generate_hours_analysis(analysis_data):

    # ==================================
    # CONFIGURAÇÕES
    # ==================================

    api_key = settings.AI_SETTINGS.get('GEMINI_API_KEY')

    model = settings.AI_SETTINGS.get(
        'GEMINI_MODEL',
        'gemini-2.5-flash'
    )

    if not api_key:
        raise ValueError(
            'A chave da API do Gemini não foi configurada.'
        )

    # ==================================
    # CLIENTE GEMINI
    # ==================================

    client = genai.Client(api_key=api_key)

    # ==================================
    # PROMPT
    # ==================================

    prompt = f"""
Você é um assistente especializado em analisar relatórios
de atividades e produtividade.

Sua tarefa é interpretar os dados de uma análise mensal de horas
e apresentar um diagnóstico objetivo e sugestões práticas.

REGRAS IMPORTANTES:

- Não invente informações.
- Não altere os valores fornecidos.
- Não realize cálculos diferentes dos apresentados.
- Utilize exclusivamente os dados recebidos.
- Considere a meta de horas informada pelo usuário.
- Considere os dias restantes do mês.
- Apresente sugestões realistas e motivadoras.
- Não seja excessivamente crítico.
- Responda em português brasileiro.
- Não utilize Markdown fora dos campos JSON.

DADOS DA ANÁLISE:

Mês: {analysis_data['month']}
Ano: {analysis_data['year']}

Meta de horas: {analysis_data['hours_goal']}

Horas realizadas: {analysis_data['completed_hours']}

Horas restantes:
{analysis_data['remaining_hours']}

Percentual da meta alcançado:
{analysis_data['completion_percentage']}%

Dias restantes:
{analysis_data['days_remaining']}

Horas necessárias por dia:
{analysis_data['required_daily_hours']}

Estudos realizados:
{analysis_data['monthly_studies']}

Relatório mensal encontrado:
{analysis_data['report_found']}

INSTRUÇÕES PARA A RESPOSTA:

No campo analysis, apresente:
1. Uma avaliação do desempenho mensal.
2. Uma comparação entre horas realizadas e meta.
3. Uma interpretação do percentual alcançado.
4. Uma avaliação da situação atual.

No campo suggestions, apresente:
1. Recomendações práticas.
2. Orientações sobre a distribuição das horas restantes.
3. Sugestões para manter ou melhorar o desempenho.

Retorne obrigatoriamente um JSON com esta estrutura:

{{
    "analysis": "Diagnóstico do desempenho mensal.",
    "suggestions": "Recomendações práticas."
}}
"""

    # ==================================
    # SOLICITAÇÃO AO GEMINI
    # ==================================

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type='application/json',
            response_schema={
                'type': 'OBJECT',
                'properties': {
                    'analysis': {
                        'type': 'STRING'
                    },
                    'suggestions': {
                        'type': 'STRING'
                    }
                },
                'required': [
                    'analysis',
                    'suggestions'
                ]
            }
        )
    )

    # ==================================
    # TRATAMENTO DA RESPOSTA
    # ==================================

    if not response.text:
        raise ValueError(
            'O Gemini não retornou uma resposta válida.'
        )

    try:

        result = json.loads(response.text)

    except json.JSONDecodeError as error:

        raise ValueError(
            'Não foi possível interpretar a resposta JSON do Gemini.'
        ) from error

    # ==================================
    # VALIDAÇÃO DOS RESULTADOS
    # ==================================

    analysis = result.get('analysis', '')

    suggestions = result.get('suggestions', '')

    if not analysis or not suggestions:
        raise ValueError(
            'O Gemini retornou uma resposta incompleta.'
        )

    return {
        'analysis': analysis,
        'suggestions': suggestions
    }