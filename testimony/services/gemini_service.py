
import json

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.conf import settings

from google import genai
from google.genai import types


# ==================================================
# CONFIGURAÇÕES DO GEMINI
# ==================================================

def _get_gemini_client():

    api_key = settings.AI_SETTINGS.get('GEMINI_API_KEY')

    if not api_key:
        raise ValueError(
            'A chave da API do Gemini não foi configurada.'
        )

    return genai.Client(api_key=api_key)


def _get_gemini_model():

    return settings.AI_SETTINGS.get(
        'GEMINI_MODEL',
        'gemini-2.5-flash'
    )


# ==================================================
# CONVERSÃO DE HORAS PARA HH:MM
# ==================================================

def _format_hours_minutes(value):

    try:

        total_minutes = int(
            (
                Decimal(str(value)) * Decimal('60')
            ).quantize(
                Decimal('1'),
                rounding=ROUND_HALF_UP
            )
        )

    except (InvalidOperation, ValueError, TypeError):

        return '00:00'

    hours = total_minutes // 60

    minutes = total_minutes % 60

    return f'{hours:02d}:{minutes:02d}'


# ==================================================
# RECUPERAR HORAS FORMATADAS
# ==================================================

def _get_hours_display(data, formatted_key, decimal_key):

    """
    Prioriza os valores HH:MM enviados pelo Django.

    Caso não existam, converte o valor decimal recebido
    para manter compatibilidade com as views existentes.
    """

    formatted_value = data.get(formatted_key)

    if formatted_value is not None:

        return str(formatted_value)

    decimal_value = data.get(decimal_key, 0)

    return _format_hours_minutes(decimal_value)


# ==================================================
# PROCESSAMENTO DA RESPOSTA DA IA
# ==================================================

def _process_gemini_response(response):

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

    analysis = result.get('analysis', '').strip()

    suggestions = result.get('suggestions', '').strip()

    if not analysis or not suggestions:

        raise ValueError(
            'O Gemini retornou uma resposta incompleta.'
        )

    return {
        'analysis': analysis,
        'suggestions': suggestions
    }


def _process_gemini_planning_response(response):

    if not response.text:

        raise ValueError(
            'O Gemini não retornou um planejamento válido.'
        )

    try:

        result = json.loads(response.text)

    except json.JSONDecodeError as error:

        raise ValueError(
            'Não foi possível interpretar o planejamento JSON do Gemini.'
        ) from error

    planning = result.get('planning', '').strip()

    if not planning:

        raise ValueError(
            'O Gemini retornou um planejamento incompleto.'
        )

    return {
        'planning': planning
    }


# ==================================================
# EXECUÇÃO COMPARTILHADA DO GEMINI
# ==================================================

def _generate_gemini_response(prompt):

    client = _get_gemini_client()

    response = client.models.generate_content(

        model=_get_gemini_model(),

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

    return _process_gemini_response(response)


def _generate_gemini_planning_response(prompt):

    client = _get_gemini_client()

    response = client.models.generate_content(

        model=_get_gemini_model(),

        contents=prompt,

        config=types.GenerateContentConfig(

            response_mime_type='application/json',

            response_schema={

                'type': 'OBJECT',

                'properties': {

                    'planning': {
                        'type': 'STRING'
                    }

                },

                'required': [
                    'planning'
                ]

            }

        )

    )

    return _process_gemini_planning_response(response)


# ==================================================
# ANÁLISE MENSAL DE HORAS
# ==================================================

def generate_monthly_hours_analysis(analysis_data):

    """
    Analisa o desempenho mensal.

    O Django realiza os cálculos.
    O Gemini interpreta os resultados.
    """

    goal = _get_hours_display(
        analysis_data,
        'hours_goal_formatted',
        'hours_goal'
    )

    completed = _get_hours_display(
        analysis_data,
        'completed_hours_formatted',
        'completed_hours'
    )

    remaining = _get_hours_display(
        analysis_data,
        'remaining_hours_formatted',
        'remaining_hours'
    )

    daily = _get_hours_display(
        analysis_data,
        'required_daily_hours_formatted',
        'required_daily_hours'
    )

    prompt = f"""
Você é um assistente especializado em análise de relatórios
de atividades e produtividade.

Sua tarefa é interpretar os dados de uma análise MENSAL
e apresentar um diagnóstico objetivo e orientações práticas.

REGRA MATEMÁTICA FUNDAMENTAL:

Todos os cálculos já foram realizados pelo sistema Django.

Os valores de horas estão apresentados no formato HH:MM.

Exemplo:
03:50 significa 3 horas e 50 minutos.
46:10 significa 46 horas e 10 minutos.

NUNCA interprete esses valores como números decimais.

NUNCA transforme 03:50 em 3.50 horas.

NUNCA realize novamente os cálculos de horas.

Utilize os valores exatamente como foram fornecidos.

REGRAS GERAIS:

- Não invente informações.
- Não altere os valores recebidos.
- Não realize cálculos matemáticos.
- Utilize exclusivamente os dados fornecidos.
- Apresente orientações realistas e motivadoras.
- Não pressione o usuário a realizar atividades excessivas.
- Considere a importância de uma rotina equilibrada.
- Não presuma disponibilidade diária.
- Responda em português brasileiro.
- Não utilize Markdown fora dos campos JSON.

DADOS DA ANÁLISE MENSAL:

Mês: {analysis_data['month']}

Ano: {analysis_data['year']}

Meta mensal: {goal} horas

Horas realizadas: {completed}

Horas restantes: {remaining}

Percentual alcançado:
{analysis_data['completion_percentage']}%

Dias restantes: {analysis_data['days_remaining']}

Média necessária por dia: {daily}

Estudos realizados:
{analysis_data.get('monthly_studies', 0)}

Relatório encontrado:
{analysis_data['report_found']}

INSTRUÇÕES:

No campo analysis:

1. Avalie o desempenho mensal.
2. Compare as horas realizadas com a meta.
3. Interprete o percentual alcançado.
4. Avalie a situação em relação ao encerramento do mês.
5. Considere a quantidade de estudos registrados.

No campo suggestions:

1. Explique quanto falta para alcançar a meta.
2. Oriente como distribuir as horas restantes.
3. Sugira uma organização equilibrada.
4. Considere dias de descanso.
5. Oriente como evitar concentrar as atividades
   nos últimos dias do mês.
6. Apresente recomendações compatíveis com os dados.

REGRAS ESPECÍFICAS:

- Não determine uma rotina obrigatória.
- Não presuma disponibilidade diária.
- Não recomende sobrecarga.
- Não sugira horas superiores à meta restante.
- Se a média diária necessária for elevada,
  reconheça a dificuldade.
- Se a meta já tiver sido alcançada,
  recomende manter a regularidade.
- Se o período tiver terminado,
  não recomende atividades para datas passadas.
- Se não houver horas restantes,
  reconheça o cumprimento da meta.

Retorne obrigatoriamente um JSON:

{{
    "analysis": "Diagnóstico do desempenho mensal.",
    "suggestions": "Orientações práticas para completar a meta."
}}
"""

    return _generate_gemini_response(prompt)


# ==================================================
# ANÁLISE ANUAL DE HORAS
# ==================================================

def generate_annual_hours_analysis(analysis_data):

    """
    Analisa o desempenho anual.

    Utiliza o mesmo padrão HH:MM da análise mensal.
    """

    goal = _get_hours_display(
        analysis_data,
        'hours_goal_formatted',
        'hours_goal'
    )

    completed = _get_hours_display(
        analysis_data,
        'completed_hours_formatted',
        'completed_hours'
    )

    remaining = _get_hours_display(
        analysis_data,
        'remaining_hours_formatted',
        'remaining_hours'
    )

    daily = _get_hours_display(
        analysis_data,
        'required_daily_hours_formatted',
        'required_daily_hours'
    )

    prompt = f"""
Você é um assistente especializado em análise de relatórios
de atividades e produtividade.

Sua tarefa é interpretar os dados de uma análise ANUAL
e apresentar um diagnóstico objetivo e orientações práticas.

REGRA MATEMÁTICA FUNDAMENTAL:

Todos os cálculos já foram realizados pelo sistema Django.

Os valores de horas estão apresentados no formato HH:MM.

Exemplo:
03:50 significa 3 horas e 50 minutos.
46:10 significa 46 horas e 10 minutos.

NUNCA interprete os valores como números decimais.

NUNCA transforme 03:50 em 3.50 horas.

NUNCA realize novamente os cálculos.

Utilize os valores exatamente como foram fornecidos.

REGRAS GERAIS:

- Não invente informações.
- Não altere os valores recebidos.
- Não realize cálculos matemáticos.
- Considere o período do ano de serviço.
- Apresente orientações realistas e motivadoras.
- Não pressione o usuário.
- Considere a importância de uma rotina equilibrada.
- Não presuma disponibilidade diária.
- Responda em português brasileiro.

DADOS DA ANÁLISE ANUAL:

Ano de serviço: {analysis_data['year']}

Início do período: {analysis_data['start_date']}

Final do período: {analysis_data['end_date']}

Meta anual: {goal} horas

Horas realizadas: {completed}

Horas restantes: {remaining}

Percentual alcançado:
{analysis_data['completion_percentage']}%

Dias restantes:
{analysis_data['days_remaining']}

Média necessária por dia: {daily}

Estudos realizados:
{analysis_data.get('annual_studies', 'Não informado')}

Relatório encontrado:
{analysis_data['report_found']}

INSTRUÇÕES:

No campo analysis:

1. Avalie o desempenho durante o ano de serviço.
2. Compare as horas realizadas com a meta.
3. Interprete o percentual alcançado.
4. Avalie a situação em relação ao encerramento do período.
5. Considere os estudos realizados, quando informados.

No campo suggestions:

1. Explique quanto falta para alcançar a meta.
2. Oriente como distribuir as horas restantes entre os meses.
3. Sugira antecipar atividades quando houver disponibilidade.
4. Evite concentrar muitas horas no último mês.
5. Considere dias de descanso.
6. Oriente como acompanhar o progresso mensal.
7. Apresente recomendações compatíveis com os dados.

REGRAS ESPECÍFICAS:

- Não determine uma rotina obrigatória.
- Não presuma disponibilidade diária.
- Não recomende sobrecarga.
- Não sugira horas superiores à meta restante.
- Não invente meses ou dias disponíveis.
- Se a meta já tiver sido alcançada,
  reconheça o cumprimento.
- Se o período tiver terminado,
  não recomende atividades para datas passadas.

Retorne obrigatoriamente um JSON:

{{
    "analysis": "Diagnóstico do desempenho anual.",
    "suggestions": "Orientações práticas para completar a meta anual."
}}
"""

    return _generate_gemini_response(prompt)


# ==================================================
# PLANEJAMENTO INTELIGENTE MENSAL
# ==================================================

def generate_monthly_smart_planning(analysis_data):

    """
    Gera alternativas de planejamento mensal.

    Todos os valores de horas são apresentados em HH:MM.
    """

    goal = _get_hours_display(
        analysis_data,
        'hours_goal_formatted',
        'hours_goal'
    )

    completed = _get_hours_display(
        analysis_data,
        'completed_hours_formatted',
        'completed_hours'
    )

    remaining = _get_hours_display(
        analysis_data,
        'remaining_hours_formatted',
        'remaining_hours'
    )

    daily = _get_hours_display(
        analysis_data,
        'required_daily_hours_formatted',
        'required_daily_hours'
    )

    prompt = f"""
Você é um planejador inteligente especializado em organização
de atividades e cumprimento equilibrado de metas.

Elabore um PLANEJAMENTO MENSAL INTELIGENTE utilizando
exclusivamente os dados fornecidos.

REGRA MATEMÁTICA:

O Django já realizou todos os cálculos.

As horas estão no formato HH:MM.

03:50 significa 3 horas e 50 minutos.

NUNCA interprete HH:MM como horas decimais.

NUNCA refaça os cálculos.

DADOS DO PLANEJAMENTO:

Mês: {analysis_data['month']}

Ano: {analysis_data['year']}

Meta mensal: {goal}

Horas realizadas: {completed}

Horas restantes: {remaining}

Percentual alcançado:
{analysis_data['completion_percentage']}%

Dias restantes:
{analysis_data['days_remaining']}

Dias de margem:
{analysis_data.get('buffer_days', 'Não informado')}

Dias considerados:
{analysis_data.get('planning_days', 'Não informado')}

Média necessária por dia: {daily}

Estudos realizados:
{analysis_data.get('monthly_studies', 0)}

Relatório encontrado:
{analysis_data['report_found']}

Data atual:
{analysis_data.get('today', 'Não informada')}

ESTRUTURA DO PLANEJAMENTO:

1. SITUAÇÃO ATUAL

Apresente a meta, as horas realizadas,
as horas restantes e o tempo disponível.

2. PLANEJAMENTO EQUILIBRADO

Apresente uma alternativa moderada de distribuição
das atividades, considerando dias livres.

3. PLANEJAMENTO ANTECIPADO

Sugira adiantar parte das horas quando houver
maior disponibilidade.

4. PLANEJAMENTO FLEXÍVEL

Apresente uma alternativa adaptável à disponibilidade
semanal do usuário.

5. MARGEM DE SEGURANÇA

Oriente como evitar deixar todas as atividades
para os últimos dias do mês.

REGRAS:

- Não invente informações.
- Não altere os valores recebidos.
- Não realize cálculos matemáticos.
- Não invente dias disponíveis.
- Não presuma disponibilidade diária.
- Não determine uma rotina obrigatória.
- Considere dias de descanso.
- Não incentive sobrecarga.
- Não sugira horas superiores ao total restante.
- Não confunda dias restantes com dias disponíveis.
- Se a meta tiver sido alcançada,
  não proponha horas adicionais.
- Se o período tiver terminado,
  não recomende atividades para datas passadas.
- Apresente alternativas realistas e adaptáveis.

Responda em português brasileiro.

Retorne obrigatoriamente um JSON:

{{
    "planning": "Planejamento mensal completo."
}}
"""

    return _generate_gemini_planning_response(prompt)


# ==================================================
# PLANEJAMENTO INTELIGENTE ANUAL
# ==================================================

def generate_annual_smart_planning(analysis_data):

    """
    Gera alternativas de planejamento anual.

    Utiliza o mesmo padrão HH:MM da análise mensal.
    """

    goal = _get_hours_display(
        analysis_data,
        'hours_goal_formatted',
        'hours_goal'
    )

    completed = _get_hours_display(
        analysis_data,
        'completed_hours_formatted',
        'completed_hours'
    )

    remaining = _get_hours_display(
        analysis_data,
        'remaining_hours_formatted',
        'remaining_hours'
    )

    daily = _get_hours_display(
        analysis_data,
        'required_daily_hours_formatted',
        'required_daily_hours'
    )

    prompt = f"""
Você é um planejador inteligente especializado em organização
de atividades e cumprimento equilibrado de metas.

Elabore um PLANEJAMENTO ANUAL INTELIGENTE utilizando
exclusivamente os dados fornecidos.

REGRA MATEMÁTICA:

O Django já realizou todos os cálculos.

As horas estão no formato HH:MM.

03:50 significa 3 horas e 50 minutos.

NUNCA interprete HH:MM como horas decimais.

NUNCA refaça os cálculos.

DADOS DO PLANEJAMENTO:

Ano de serviço: {analysis_data['year']}

Início do período: {analysis_data['start_date']}

Encerramento: {analysis_data['end_date']}

Meta anual: {goal}

Horas realizadas: {completed}

Horas restantes: {remaining}

Percentual alcançado:
{analysis_data['completion_percentage']}%

Dias restantes:
{analysis_data['days_remaining']}

Média necessária por dia: {daily}

Meses restantes:
{analysis_data.get('months_remaining', 'Não informado')}

Meses considerados:
{analysis_data.get('planning_months', 'Não informado')}

Estudos realizados:
{analysis_data.get('annual_studies', 'Não informado')}

Relatório encontrado:
{analysis_data['report_found']}

Data atual:
{analysis_data.get('today', 'Não informada')}

ESTRUTURA DO PLANEJAMENTO:

1. SITUAÇÃO ATUAL

Apresente a meta anual, as horas realizadas,
as horas restantes e o tempo disponível.

2. PLANEJAMENTO EQUILIBRADO

Apresente uma alternativa de distribuição das horas
entre os meses disponíveis.

3. PLANEJAMENTO ANTECIPADO

Sugira adiantar parte das atividades nos meses
com maior disponibilidade.

4. PLANEJAMENTO FLEXÍVEL

Apresente uma alternativa que permita variar
a quantidade de horas entre os meses.

5. MARGEM DE SEGURANÇA

Oriente como acompanhar o progresso e evitar
concentrar atividades no encerramento do período.

REGRAS:

- Não invente informações.
- Não altere os valores recebidos.
- Não realize cálculos matemáticos.
- Respeite as datas de início e encerramento.
- Não presuma que o ano de serviço corresponde ao ano civil.
- Não invente meses disponíveis.
- Não presuma disponibilidade diária.
- Não determine uma rotina obrigatória.
- Considere dias de descanso.
- Não incentive sobrecarga.
- Não sugira horas superiores ao total restante.
- Não apresente estimativas como cálculos exatos.
- Se a meta tiver sido alcançada,
  não proponha horas adicionais.
- Se o período tiver terminado,
  não recomende atividades para datas passadas.
- Apresente alternativas realistas e adaptáveis.

Responda em português brasileiro.

Retorne obrigatoriamente um JSON:

{{
    "planning": "Planejamento anual completo."
}}
"""

    return _generate_gemini_planning_response(prompt)
