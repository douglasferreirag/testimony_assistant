import json
import logging
import random

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.conf import settings

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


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

    Caso não existam, converte o valor decimal recebido.
    """

    formatted_value = data.get(formatted_key)

    if formatted_value is not None:

        return str(formatted_value)

    decimal_value = data.get(decimal_key, 0)

    return _format_hours_minutes(decimal_value)


# ==================================================
# PROCESSAMENTO DA RESPOSTA DA IA
# ==================================================

def _extract_json_response(response, description):

    response_text = response.text

    if not response_text:

        raise ValueError(
            f'O Gemini não retornou uma resposta válida para {description}.'
        )

    try:

        result = json.loads(response_text)

    except json.JSONDecodeError as error:

        logger.error(
            'Erro ao interpretar JSON do Gemini: %s',
            response_text[:500]
        )

        raise ValueError(
            f'Não foi possível interpretar a resposta JSON de {description}.'
        ) from error

    if not isinstance(result, dict):

        raise ValueError(
            f'O Gemini retornou um formato inválido para {description}.'
        )

    return result


def _process_gemini_response(response):

    result = _extract_json_response(
        response,
        'análise'
    )

    analysis = result.get('analysis', '')

    suggestions = result.get('suggestions', '')

    if not isinstance(analysis, str):

        raise ValueError(
            'O diagnóstico retornado pelo Gemini possui formato inválido.'
        )

    if not isinstance(suggestions, str):

        raise ValueError(
            'As sugestões retornadas pelo Gemini possuem formato inválido.'
        )

    analysis = analysis.strip()

    suggestions = suggestions.strip()

    if not analysis or not suggestions:

        raise ValueError(
            'O Gemini retornou uma análise incompleta.'
        )

    return {
        'analysis': analysis,
        'suggestions': suggestions
    }


def _process_gemini_planning_response(response):

    result = _extract_json_response(
        response,
        'planejamento'
    )

    planning = result.get('planning', '')

    if not isinstance(planning, str):

        raise ValueError(
            'O planejamento retornado pelo Gemini possui formato inválido.'
        )

    planning = planning.strip()

    if not planning:

        raise ValueError(
            'O Gemini retornou um planejamento vazio.'
        )

    return {
        'planning': planning
    }


# ==================================================
# EXECUÇÃO COMPARTILHADA DO GEMINI
# ==================================================

def _generate_gemini_response(prompt):

    logger.info(
        'Iniciando chamada ao Gemini para análise.'
    )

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

    logger.info(
        'Resposta de análise recebida do Gemini.'
    )

    return _process_gemini_response(response)


def _generate_gemini_planning_response(prompt):

    logger.info(
        'Iniciando chamada ao Gemini para planejamento.'
    )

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

    logger.info(
        'Resposta de planejamento recebida do Gemini.'
    )

    return _process_gemini_planning_response(response)


# ==================================================
# ANÁLISE MENSAL DE HORAS
# ==================================================

def generate_monthly_hours_analysis(analysis_data):

    """
    Analisa o desempenho mensal.

    Django realiza os cálculos.
    Gemini interpreta os resultados.
    """

    logger.info(
        'Preparando análise mensal com Gemini.'
    )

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

    Utiliza o padrão HH:MM.
    """

    logger.info(
        'Preparando análise anual com Gemini.'
    )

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
    Gera estratégias inteligentes e flexíveis para
    alcançar a meta mensal antecipadamente.

    Django fornece os dados e cálculos.
    Gemini atua como planejador estratégico.
    """

    logger.info(
        'Preparando planejamento inteligente mensal.'
    )

    # ==============================================
    # OBTENÇÃO DOS DADOS FORMATADOS
    # ==============================================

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

    # ==============================================
    # ESTRATÉGIAS DISPONÍVEIS
    # ==============================================

    strategies = [

        {
            'name': 'Antecipação progressiva',

            'description': """
Priorize realizar uma parte maior das atividades
nos primeiros dias disponíveis, criando uma margem
de segurança para o restante do mês.
"""
        },

        {
            'name': 'Distribuição flexível',

            'description': """
Distribua as atividades de maneira flexível,
alternando dias de maior dedicação com dias
de menor dedicação ou descanso.
"""
        },

        {
            'name': 'Conclusão por etapas',

            'description': """
Organize o cumprimento da meta em etapas
progressivas, acompanhando o avanço até
a conclusão antecipada.
"""
        },

        {
            'name': 'Margem antecipada',

            'description': """
Busque criar uma margem de segurança antes
do encerramento do mês, evitando depender
dos últimos dias para atingir a meta.
"""
        },

        {
            'name': 'Ritmo adaptável',

            'description': """
Priorize uma estratégia adaptável, considerando
o tempo disponível e permitindo ajustar
a intensidade das atividades ao longo do mês.
"""
        },

        {
            'name': 'Equilíbrio estratégico',

            'description': """
Combine regularidade e flexibilidade, evitando
concentrar todas as atividades em poucos dias
e preservando oportunidades de descanso.
"""
        }

    ]

    # ==============================================
    # ESCOLHA DA ESTRATÉGIA
    # ==============================================

    selected_strategy = random.choice(strategies)

    logger.info(
        'Estratégia selecionada: %s',
        selected_strategy['name']
    )

    # ==============================================
    # DADOS COMPLEMENTARES
    # ==============================================

    month = analysis_data.get('month')

    year = analysis_data.get('year')

    today = analysis_data.get(
        'today',
        'Não informada'
    )

    month_end = analysis_data.get(
        'month_end',
        'Não informado'
    )

    last_record_date = analysis_data.get(
        'last_record_date',
        'Nenhum registro informado'
    )

    completion_percentage = analysis_data.get(
        'completion_percentage',
        0
    )

    days_remaining = analysis_data.get(
        'days_remaining',
        0
    )

    buffer_days = analysis_data.get(
        'buffer_days',
        0
    )

    planning_days = analysis_data.get(
        'planning_days',
        0
    )

    monthly_studies = analysis_data.get(
        'monthly_studies',
        0
    )

    report_found = analysis_data.get(
        'report_found',
        False
    )

    # ==============================================
    # PROMPT DO PLANEJADOR INTELIGENTE
    # ==============================================

    prompt = f"""
Você é um PLANEJADOR ESTRATÉGICO INTELIGENTE,
especialista em análise de dados, organização
de atividades e cumprimento antecipado de metas.

Sua função é transformar dados reais em uma
estratégia prática, flexível e equilibrada.

Você não é um simples analisador de resultados.

Você deve pensar como um planejador que procura
a melhor maneira de alcançar uma meta antes
do prazo final, respeitando as limitações
e informações disponíveis.

==================================================
ESTRATÉGIA DESTA EXECUÇÃO
==================================================

Estratégia selecionada: {selected_strategy['name']}

Diretriz:

{selected_strategy['description']}

Utilize essa abordagem como orientação principal
do planejamento.

Não repita simplesmente a descrição.
Transforme-a em uma estratégia prática baseada
nos dados recebidos.

==================================================
REGRA FUNDAMENTAL: FIDELIDADE AOS DADOS
==================================================

Todos os cálculos foram realizados pelo Django.

Você deve trabalhar exclusivamente com os valores
fornecidos.

As horas estão no formato HH:MM.

Exemplo:

03:50 significa 3 horas e 50 minutos.

NUNCA interprete HH:MM como horas decimais.

NUNCA refaça cálculos.

NUNCA altere os valores recebidos.

NUNCA invente informações.

NUNCA complete dados ausentes com suposições.

NUNCA apresente estimativas como se fossem
informações confirmadas.

Se algum dado necessário não estiver disponível,
informe essa limitação.

==================================================
DADOS REAIS DO PLANEJAMENTO
==================================================

Mês: {month}

Ano: {year}

Data atual: {today}

Encerramento do mês: {month_end}

Último registro de atividade: {last_record_date}

Meta mensal: {goal}

Horas realizadas: {completed}

Horas restantes: {remaining}

Percentual da meta alcançado: {completion_percentage}%

Dias restantes: {days_remaining}

Dias reservados como margem de segurança: {buffer_days}

Dias considerados para planejamento: {planning_days}

Média diária calculada pelo Django: {daily}

Estudos registrados: {monthly_studies}

Relatório encontrado: {report_found}

==================================================
OBJETIVO DO PLANEJAMENTO
==================================================

Desenvolva uma estratégia para alcançar a meta
mensal antecipadamente, sempre que os dados
permitirem.

O planejamento deve ser:

- Estratégico.
- Flexível.
- Realista.
- Progressivo.
- Baseado em dados.
- Adaptável ao tempo disponível.
- Equilibrado, sem incentivar sobrecarga.

Não determine uma rotina obrigatória.

Não presuma que todos os dias possuem
a mesma disponibilidade.

Não invente compromissos, horários ou
possibilidades de realização de atividades.

==================================================
ESTRUTURA DA RESPOSTA
==================================================

1. ESTRATÉGIA ESCOLHIDA

Apresente o nome da estratégia selecionada
e explique brevemente como ela pode ajudar
a alcançar a meta antecipadamente.

2. SITUAÇÃO ATUAL

Interprete os dados recebidos.

Considere a meta, as horas realizadas,
as horas restantes e o tempo disponível.

Não repita todos os números desnecessariamente.

3. PLANO DE EXECUÇÃO

Apresente uma maneira prática de organizar
as atividades restantes.

A proposta deve respeitar a estratégia escolhida
e os dias disponíveis.

4. ANTECIPAÇÃO DA META

Explique como aproveitar o tempo disponível
para buscar a conclusão antes do encerramento
do mês.

Não invente uma data de conclusão.

Não prometa que a meta será atingida
antecipadamente.

5. FLEXIBILIDADE E DESCANSO

Explique como adaptar o planejamento caso
alguns dias tenham menor disponibilidade.

Considere a margem de segurança informada
pelo Django.

6. ACOMPANHAMENTO

Apresente uma orientação simples para acompanhar
o progresso e ajustar a estratégia conforme
os próximos registros.

==================================================
REGRAS ESPECIAIS
==================================================

- Se a meta já foi alcançada, não proponha
  atividades adicionais para cumprir essa meta.

- Se não houver horas restantes, reconheça
  a conclusão do objetivo.

- Se não houver dias disponíveis, não recomende
  atividades para datas passadas.

- Se o período estiver encerrado, informe que
  não existe mais tempo disponível para executar
  um planejamento naquele mês.

- Se não houver registros, não invente um ritmo
  anterior de atividades.

- Se o percentual estiver baixo, não recomende
  sobrecarga como solução.

- Se o tempo disponível for limitado, seja realista.

- Não recomende quantidade de horas superior
  ao total restante.

- Não invente datas de conclusão.

- Não invente dias disponíveis.

- Não invente estudos realizados.

- Não transforme a média diária em obrigação.

- Não apresente cálculos que não foram fornecidos
  pelo Django.

- Priorize a conclusão antecipada, mas nunca
  sacrifique o equilíbrio do planejamento.

- Seja objetivo, profissional e estratégico.

- A resposta deve apresentar uma proposta diferente
  conforme a estratégia selecionada.

==================================================
FORMATO DA RESPOSTA
==================================================

Responda em português brasileiro.

Retorne obrigatoriamente um JSON válido,
sem markdown e sem texto fora do JSON.

Estrutura obrigatória:

{{
    "planning": "Planejamento estratégico mensal completo."
}}
"""

    # ==============================================
    # CHAMADA AO GEMINI
    # ==============================================

    logger.info(
        'Enviando planejamento mensal ao Gemini. Mês=%s, Ano=%s',
        month,
        year
    )

    result = _generate_gemini_planning_response(prompt)

    logger.info(
        'Planejamento mensal recebido com sucesso.'
    )

    return result