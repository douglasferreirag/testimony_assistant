
import logging
import random

from datetime import date, timedelta

from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_HALF_UP,
    ROUND_CEILING
)

from django.shortcuts import render
from django.db.models import Sum, Count, Max
from django.utils import timezone

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.agents.planner.monthly.coordinators.monthly_planning_coordinator import (
    coordinate_monthly_planning
)

from testimony.services.agents.planner.monthly.presenters.monthly_planning_presenter import (
    present_monthly_planning
)


logger = logging.getLogger(__name__)


# ==================================
# LIMITES DE EXIBIÇÃO
# ==================================

MAX_MONTHLY_OPPORTUNITIES = 2

MAX_MONTHLY_RECOMMENDATIONS = 2

MAX_PERFORMANCE_GUIDANCE = 3

MAX_CONTINGENCY_STRATEGIES = 3

MAX_PRIORITY_ACTIONS = 3


# ==================================
# FUNÇÃO AUXILIAR
# CONVERTER MINUTOS EM HH:MM
# ==================================

def format_minutes(total_minutes):

    total_minutes = max(
        int(total_minutes),
        0
    )

    hours = total_minutes // 60

    minutes = total_minutes % 60

    return f'{hours:02d}:{minutes:02d}'


# ==================================
# FUNÇÃO AUXILIAR
# RECUPERAR DADOS DO ESTRATEGISTA
# ==================================

def get_monthly_strategy(ai_results):

    if not isinstance(ai_results, dict):

        return {}

    strategy = ai_results.get(
        'strategy',
        {}
    )

    if isinstance(strategy, list):

        if not strategy:

            return {}

        strategy = strategy[0]

    if not isinstance(strategy, dict):

        return {}

    return strategy


# ==================================
# FUNÇÃO AUXILIAR
# RECUPERAR DADOS DE UM AGENTE
# ==================================

def get_monthly_agent_data(
    ai_results,
    agent_name
):

    """
    Recupera os resultados de um agente específico.

    Aceita resultados no formato de dicionário
    ou lista contendo um dicionário.
    """

    if not isinstance(ai_results, dict):

        return {}

    agent_data = ai_results.get(
        agent_name,
        {}
    )

    if isinstance(agent_data, list):

        if not agent_data:

            return {}

        agent_data = agent_data[0]

    if not isinstance(agent_data, dict):

        return {}

    return agent_data


# ==================================
# FUNÇÃO AUXILIAR
# SELECIONAR OPORTUNIDADES
# ==================================

def select_monthly_opportunities(
    ai_results,
    limit=MAX_MONTHLY_OPPORTUNITIES
):

    """
    Seleciona aleatoriamente oportunidades ministeriais.

    Responsabilidades:

    - Recuperar oportunidades do estrategista.
    - Descartar itens inválidos.
    - Evitar oportunidades sem descrição.
    - Selecionar até o limite estabelecido.
    - Adaptar os dados para apresentação no template.
    """

    strategy = get_monthly_strategy(
        ai_results
    )

    opportunities = strategy.get(
        'opportunities',
        []
    )

    if not isinstance(opportunities, list):

        return []

    valid_opportunities = [

        opportunity

        for opportunity in opportunities

        if (
            isinstance(opportunity, dict)
            and opportunity.get('area')
            and opportunity.get('description')
        )

    ]

    if not valid_opportunities:

        return []

    selected = random.sample(
        valid_opportunities,
        k=min(limit, len(valid_opportunities))
    )

    selected_opportunities = []

    for opportunity in selected:

        selected_opportunities.append({

            'name': opportunity.get(
                'area',
                'Oportunidade ministerial'
            ),

            'description': opportunity.get(
                'description',
                ''
            ),

            'icon': 'bi bi-lightbulb-fill'

        })

    return selected_opportunities


# ==================================
# FUNÇÃO AUXILIAR
# SELECIONAR RECOMENDAÇÕES
# MINISTERIAIS
# ==================================

def select_monthly_recommendations(
    ai_results,
    limit=MAX_MONTHLY_RECOMMENDATIONS
):

    """
    Seleciona aleatoriamente recomendações ministeriais.

    A seleção acontece na view, não no agente de IA.
    """

    strategy = get_monthly_strategy(
        ai_results
    )

    recommendations = strategy.get(
        'ministry_recommendations',
        []
    )

    if not isinstance(recommendations, list):

        return []

    # ==================================
    # VALIDAÇÃO DAS RECOMENDAÇÕES
    # ==================================

    valid_recommendations = []

    for recommendation in recommendations:

        if not isinstance(recommendation, dict):

            continue

        area = recommendation.get('area')

        recommendation_text = recommendation.get(
            'recommendation'
        )

        reason = recommendation.get('reason')

        priority = recommendation.get(
            'priority',
            'medium'
        )

        if not area or not recommendation_text or not reason:

            continue

        priority = str(priority).lower().strip()

        if priority not in ['high', 'medium', 'low']:

            priority = 'medium'

        valid_recommendations.append({

            'area': area,

            'recommendation': recommendation_text,

            'reason': reason,

            'priority': priority

        })

    if not valid_recommendations:

        return []

    # ==================================
    # SELEÇÃO ALEATÓRIA
    # ==================================

    selected = random.sample(
        valid_recommendations,
        k=min(limit, len(valid_recommendations))
    )

    # ==================================
    # ADAPTAÇÃO PARA O TEMPLATE
    # ==================================

    selected_recommendations = []

    priority_labels = {

        'high': 'Alta',

        'medium': 'Média',

        'low': 'Baixa'

    }

    for recommendation in selected:

        priority = recommendation['priority']

        selected_recommendations.append({

            'area': recommendation['area'],

            'recommendation': recommendation['recommendation'],

            'reason': recommendation['reason'],

            'priority': priority,

            'priority_label': priority_labels[priority],

            'icon': 'bi bi-compass-fill'

        })

    return selected_recommendations


# ==================================
# FUNÇÃO AUXILIAR
# SELECIONAR CARDS DINÂMICOS
# ==================================

def select_monthly_dynamic_cards(
    ai_results,
    field,
    limit=3,
    icon='bi bi-lightbulb-fill',
    fallback_title='Recomendação'
):

    """
    Seleciona cards dinâmicos produzidos pelos agentes.

    Prioridade de recuperação:

    1. Agente avaliador.
    2. Estrategista, como alternativa.

    Estrutura esperada:

    [
        {
            'title': 'Título da recomendação',
            'description': 'Descrição da recomendação.'
        }
    ]
    """

    # ==================================
    # RECUPERAR DADOS DO AVALIADOR
    # ==================================

    evaluator = get_monthly_agent_data(
        ai_results,
        'evaluator'
    )

    items = evaluator.get(
        field,
        []
    )

    # ==================================
    # COMPATIBILIDADE COM ESTRATEGISTA
    # ==================================

    if not isinstance(items, list) or not items:

        strategy = get_monthly_strategy(
            ai_results
        )

        items = strategy.get(
            field,
            []
        )

    if not isinstance(items, list):

        return []

    # ==================================
    # VALIDAÇÃO DOS CARDS
    # ==================================

    valid_items = []

    seen_items = set()

    for item in items:

        if not isinstance(item, dict):

            continue

        title = item.get('title')

        description = item.get('description')

        if not isinstance(description, str):

            continue

        description = description.strip()

        if not description:

            continue

        if not isinstance(title, str):

            title = fallback_title

        title = title.strip()

        if not title:

            title = fallback_title

        # ==================================
        # EVITAR DUPLICIDADES
        # ==================================

        unique_key = (
            title.casefold(),
            description.casefold()
        )

        if unique_key in seen_items:

            continue

        seen_items.add(unique_key)

        valid_items.append({

            'title': title,

            'description': description,

            'icon': icon

        })

    if not valid_items:

        return []

    # ==================================
    # SELEÇÃO ALEATÓRIA
    # ==================================

    selected = random.sample(
        valid_items,
        k=min(limit, len(valid_items))
    )

    return selected


# ==================================
# VIEW
# PLANEJAMENTO MENSAL DE HORAS
# ==================================

def planner_of_monthly_hours(request):

    today = timezone.localdate()

    # ==================================
    # PARÂMETROS INICIAIS
    # ==================================

    selected_month = today.month

    selected_year = today.year

    analysis_type = 'monthly'

    hours_goal = Decimal('0.0')

    # ==================================
    # RESULTADOS DO BANCO DE DADOS
    # ==================================

    monthly_hours = Decimal('0.0')

    monthly_studies = 0

    remaining_hours = Decimal('0.0')

    completion_percentage = Decimal('0.0')

    monthly_report_found = False

    last_record_date = None

    # ==================================
    # RESULTADOS FORMATADOS
    # ==================================

    hours_goal_formatted = '00:00'

    monthly_hours_formatted = '00:00'

    remaining_hours_formatted = '00:00'

    required_daily_hours_formatted = '00:00'

    # ==================================
    # DADOS DO PLANEJAMENTO
    # ==================================

    days_remaining = 0

    buffer_days = 0

    planning_days = 0

    required_daily_hours = Decimal('0.0')

    required_daily_minutes = 0

    # ==================================
    # RESULTADOS DOS AGENTES DE IA
    # ==================================

    ai_analysis = None

    ai_results = None

    raw_ai_results = None

    ai_suggestions = None

    analysis_data = None

    # ==================================
    # OPORTUNIDADES MINISTERIAIS
    # ==================================

    selected_opportunities = []

    # ==================================
    # RECOMENDAÇÕES MINISTERIAIS
    # ==================================

    selected_recommendations = []

    # ==================================
    # ORIENTAÇÕES BASEADAS NO DESEMPENHO
    # ==================================

    selected_performance_guidance = []

    # ==================================
    # ESTRATÉGIAS PARA IMPREVISTOS
    # ==================================

    selected_contingency_strategies = []

    # ==================================
    # AÇÕES PRIORITÁRIAS
    # ==================================

    selected_priority_actions = []

    errors = []

    # ==================================
    # RECEBIMENTO DO FORMULÁRIO
    # ==================================

    if request.method == 'POST':

        selected_month = request.POST.get('mes')

        selected_year = request.POST.get('ano')

        analysis_type = request.POST.get(
            'tipo_analise',
            'monthly'
        )

        goal_input = request.POST.get('meta_horas')

        # ==================================
        # VALIDAÇÃO DOS PARÂMETROS
        # ==================================

        try:

            year = int(selected_year)

            month = int(selected_month)

            hours_goal = Decimal(str(goal_input))

            # ----------------------------------
            # VALIDAÇÃO DO ANO
            # ----------------------------------

            if year < 1900 or year > today.year:

                raise ValueError(
                    'Ano informado inválido.'
                )

            # ----------------------------------
            # VALIDAÇÃO DO MÊS
            # ----------------------------------

            if month < 1 or month > 12:

                raise ValueError(
                    'Mês informado inválido.'
                )

            # ----------------------------------
            # VALIDAÇÃO DE PERÍODO FUTURO
            # ----------------------------------

            if year == today.year and month > today.month:

                raise ValueError(
                    'Não é possível planejar um mês futuro.'
                )

            # ----------------------------------
            # VALIDAÇÃO DA META
            # ----------------------------------

            if not hours_goal.is_finite() or hours_goal <= 0:

                raise ValueError(
                    'A meta de horas deve ser maior que zero.'
                )

            # ----------------------------------
            # VALIDAÇÃO DO TIPO DE ANÁLISE
            # ----------------------------------

            if analysis_type != 'monthly':

                raise ValueError(
                    'Tipo de análise inválido.'
                )

            # ----------------------------------
            # CONVERSÃO DA META PARA MINUTOS
            # ----------------------------------

            goal_minutes = int(
                (
                    hours_goal * Decimal('60')
                ).quantize(
                    Decimal('1'),
                    rounding=ROUND_HALF_UP
                )
            )

            if goal_minutes <= 0:

                raise ValueError(
                    'A meta informada precisa representar '
                    'pelo menos um minuto.'
                )

        except (
            ValueError,
            TypeError,
            InvalidOperation
        ):

            errors.append(
                'Informe corretamente o mês, o ano e a meta de horas.'
            )

        else:

            # ==================================
            # CONSULTA DOS REGISTROS MENSAIS
            # ==================================

            monthly_reports = MonthlyReport.objects.filter(
                date__month=month,
                date__year=year
            )

            # ==================================
            # CONSOLIDAÇÃO DOS ESTUDOS E REGISTROS
            # ==================================

            monthly_totals = monthly_reports.aggregate(

                total_studies=Sum('studies'),

                total_reports=Count('id'),

                latest_record=Max('date')

            )

            monthly_report_found = (
                monthly_totals['total_reports'] > 0
            )

            monthly_studies = (
                monthly_totals['total_studies'] or 0
            )

            last_record_date = monthly_totals['latest_record']

            # ==================================
            # SOMA DAS HORAS EM MINUTOS
            # ==================================

            total_minutes = 0

            for report in monthly_reports.only('hours_worked'):

                if report.hours_worked:

                    report_minutes = int(
                        report.hours_worked.total_seconds() // 60
                    )

                    total_minutes += report_minutes

            # ==================================
            # CONVERSÃO DOS RESULTADOS
            # ==================================

            monthly_hours = (
                Decimal(total_minutes) /
                Decimal('60')
            )

            # ==================================
            # COMPARAÇÃO COM A META
            # ==================================

            remaining_minutes = max(
                goal_minutes - total_minutes,
                0
            )

            remaining_hours = (
                Decimal(remaining_minutes) /
                Decimal('60')
            )

            completion_percentage = (
                Decimal(total_minutes) /
                Decimal(goal_minutes) *
                Decimal('100')
            ).quantize(
                Decimal('0.01')
            )

            # ==================================
            # IDENTIFICAÇÃO DO INÍCIO E FIM DO MÊS
            # ==================================

            month_start = date(
                year,
                month,
                1
            )

            if month == 12:

                next_month = date(
                    year + 1,
                    1,
                    1
                )

            else:

                next_month = date(
                    year,
                    month + 1,
                    1
                )

            month_end = next_month - timedelta(days=1)

            # ==================================
            # CÁLCULO DOS DIAS DISPONÍVEIS
            # ==================================

            if year == today.year and month == today.month:

                reference_date = today

                days_remaining = (
                    month_end - reference_date
                ).days + 1

            else:

                days_remaining = 0

            # ==================================
            # RESERVA DE DIAS PARA FLEXIBILIDADE
            # ==================================

            if days_remaining >= 7:

                buffer_days = 3

            elif days_remaining >= 3:

                buffer_days = 1

            else:

                buffer_days = 0

            planning_days = max(
                days_remaining - buffer_days,
                0
            )

            # ==================================
            # HORAS NECESSÁRIAS POR DIA
            # ==================================

            required_daily_minutes = 0

            if remaining_minutes > 0 and planning_days > 0:

                required_daily_minutes = int(
                    (
                        Decimal(remaining_minutes) /
                        Decimal(planning_days)
                    ).quantize(
                        Decimal('1'),
                        rounding=ROUND_CEILING
                    )
                )

                required_daily_hours = (
                    Decimal(required_daily_minutes) /
                    Decimal('60')
                )

            # ==================================
            # FORMATAÇÃO DOS RESULTADOS
            # ==================================

            hours_goal_formatted = format_minutes(
                goal_minutes
            )

            monthly_hours_formatted = format_minutes(
                total_minutes
            )

            remaining_hours_formatted = format_minutes(
                remaining_minutes
            )

            required_daily_hours_formatted = format_minutes(
                required_daily_minutes
            )

            # ==================================
            # DADOS PARA OS AGENTES DE IA
            # ==================================

            analysis_data = {

                'analysis_type': 'monthly',

                'month': month,

                'year': year,

                'today': today.strftime('%d/%m/%Y'),

                'month_start': month_start.strftime('%d/%m/%Y'),

                'month_end': month_end.strftime('%d/%m/%Y'),

                'last_record_date': (
                    last_record_date.strftime('%d/%m/%Y')
                    if last_record_date
                    else None
                ),

                # ----------------------------------
                # VALORES FORMATADOS
                # ----------------------------------

                'hours_goal_formatted': (
                    hours_goal_formatted
                ),

                'completed_hours_formatted': (
                    monthly_hours_formatted
                ),

                'remaining_hours_formatted': (
                    remaining_hours_formatted
                ),

                'required_daily_hours_formatted': (
                    required_daily_hours_formatted
                ),

                # ----------------------------------
                # INDICADORES
                # ----------------------------------

                'completion_percentage': float(
                    completion_percentage
                ),

                'monthly_studies': monthly_studies,

                'report_found': monthly_report_found,

                # ----------------------------------
                # DISPONIBILIDADE DE TEMPO
                # ----------------------------------

                'days_remaining': days_remaining,

                'buffer_days': buffer_days,

                'planning_days': planning_days,

                # ----------------------------------
                # VALORES NUMÉRICOS
                # ----------------------------------

                'hours_goal': float(hours_goal),

                'completed_hours': float(monthly_hours),

                'remaining_hours': float(remaining_hours),

                'required_daily_hours': float(
                    required_daily_hours
                ),

                'goal_minutes': goal_minutes,

                'completed_minutes': total_minutes,

                'remaining_minutes': remaining_minutes,

                'required_daily_minutes': (
                    required_daily_minutes
                ),

            }

            # ==================================
            # COORDENAÇÃO DOS AGENTES DE IA
            # ==================================

            try:

                logger.info(
                    'Iniciando coordenador de planejamento mensal: '
                    'mês=%s, ano=%s',
                    month,
                    year
                )

                raw_ai_results = coordinate_monthly_planning(
                    analysis_data
                )

                # ==================================
                # VALIDAÇÃO DO RETORNO ORIGINAL
                # ==================================

                if not isinstance(raw_ai_results, dict):

                    raise ValueError(
                        'O coordenador retornou um formato inválido.'
                    )

                required_agents = [
                    'analyst',
                    'strategy',
                    'schedule',
                    'evaluator'
                ]

                for agent in required_agents:

                    if agent not in raw_ai_results:

                        raise ValueError(
                            f'Resultado do agente {agent} não encontrado.'
                        )

                    if not raw_ai_results[agent]:

                        raise ValueError(
                            f'O agente {agent} retornou resultado vazio.'
                        )

                # ==================================
                # NORMALIZAÇÃO DO ESTRATEGISTA
                # ==================================

                presenter_input = dict(raw_ai_results)

                strategy_result = presenter_input.get(
                    'strategy'
                )

                if isinstance(strategy_result, list):

                    if not strategy_result:

                        raise ValueError(
                            'O estrategista retornou uma lista vazia.'
                        )

                    strategy_result = strategy_result[0]

                if not isinstance(strategy_result, dict):

                    raise ValueError(
                        'O formato do resultado do estrategista é inválido.'
                    )

                presenter_input['strategy'] = strategy_result

                # ==================================
                # PREPARAÇÃO PARA APRESENTAÇÃO
                # ==================================

                ai_results = present_monthly_planning(
                    presenter_input
                )

                if not isinstance(ai_results, dict):

                    raise ValueError(
                        'Não foi possível organizar os resultados dos agentes.'
                    )

                # ==================================
                # RESULTADOS PARA SELEÇÃO DOS CARDS
                # ==================================

                card_results = dict(ai_results)

                # Preserva os dados originais do avaliador.
                # Isso garante acesso aos cards mesmo que
                # o presenter ainda não os normalize.

                evaluator_result = raw_ai_results.get(
                    'evaluator',
                    {}
                )

                if isinstance(evaluator_result, list):

                    evaluator_result = (
                        evaluator_result[0]
                        if evaluator_result
                        else {}
                    )

                if isinstance(evaluator_result, dict):

                    card_results['evaluator'] = evaluator_result

                # ==================================
                # SELEÇÃO DAS OPORTUNIDADES
                # ==================================

                selected_opportunities = select_monthly_opportunities(
                    card_results,
                    limit=MAX_MONTHLY_OPPORTUNITIES
                )

                logger.info(
                    'Seleção de oportunidades concluída: %s selecionadas.',
                    len(selected_opportunities)
                )

                # ==================================
                # SELEÇÃO DAS RECOMENDAÇÕES
                # MINISTERIAIS
                # ==================================

                selected_recommendations = select_monthly_recommendations(
                    card_results,
                    limit=MAX_MONTHLY_RECOMMENDATIONS
                )

                logger.info(
                    'Seleção de recomendações ministeriais concluída: '
                    '%s selecionadas.',
                    len(selected_recommendations)
                )

                # ==================================
                # SELEÇÃO DAS ORIENTAÇÕES
                # BASEADAS NO DESEMPENHO
                # ==================================

                selected_performance_guidance = (
                    select_monthly_dynamic_cards(

                        ai_results=card_results,

                        field='performance_guidance',

                        limit=MAX_PERFORMANCE_GUIDANCE,

                        icon='bi bi-graph-up-arrow',

                        fallback_title='Orientação sobre o desempenho'

                    )
                )

                logger.info(
                    'Orientações baseadas no desempenho selecionadas: %s.',
                    len(selected_performance_guidance)
                )

                # ==================================
                # SELEÇÃO DAS ESTRATÉGIAS
                # PARA IMPREVISTOS
                # ==================================

                selected_contingency_strategies = (
                    select_monthly_dynamic_cards(

                        ai_results=card_results,

                        field='contingency_strategies',

                        limit=MAX_CONTINGENCY_STRATEGIES,

                        icon='bi bi-calendar2-check-fill',

                        fallback_title='Estratégia para imprevistos'

                    )
                )

                logger.info(
                    'Estratégias para imprevistos selecionadas: %s.',
                    len(selected_contingency_strategies)
                )

                # ==================================
                # SELEÇÃO DAS AÇÕES PRIORITÁRIAS
                # ==================================

                selected_priority_actions = (
                    select_monthly_dynamic_cards(

                        ai_results=card_results,

                        field='priority_actions',

                        limit=MAX_PRIORITY_ACTIONS,

                        icon='bi bi-flag-fill',

                        fallback_title='Ação prioritária'

                    )
                )

                logger.info(
                    'Ações prioritárias selecionadas: %s.',
                    len(selected_priority_actions)
                )

                # ==================================
                # MENSAGEM DE SUCESSO
                # ==================================

                ai_analysis = (
                    'Planejamento mensal elaborado por múltiplos '
                    'agentes de inteligência artificial.'
                )

                logger.info(
                    'Planejamento mensal concluído com sucesso.'
                )

            except Exception:

                logger.exception(
                    'Erro ao executar coordenador de planejamento mensal.'
                )

                ai_analysis = (
                    'Não foi possível gerar o planejamento estratégico '
                    'neste momento. Os dados do período foram '
                    'calculados normalmente.'
                )

                ai_suggestions = (
                    'Tente gerar o planejamento novamente.'
                )

                ai_results = None

                raw_ai_results = None

                selected_opportunities = []

                selected_recommendations = []

                selected_performance_guidance = []

                selected_contingency_strategies = []

                selected_priority_actions = []

    # ==================================
    # CONTEXTO DO TEMPLATE
    # ==================================

    context = {

        # ----------------------------------
        # PARÂMETROS DO PERÍODO
        # ----------------------------------

        'mes_atual': today.month,

        'ano_atual': today.year,

        'selected_month': selected_month,

        'selected_year': selected_year,

        'analysis_type': analysis_type,

        # ----------------------------------
        # RESULTADOS DO BANCO DE DADOS
        # ----------------------------------

        'hours_goal': hours_goal,

        'monthly_hours': monthly_hours,

        'monthly_studies': monthly_studies,

        'remaining_hours': remaining_hours,

        'completion_percentage': completion_percentage,

        # ----------------------------------
        # PLANEJAMENTO
        # ----------------------------------

        'days_remaining': days_remaining,

        'buffer_days': buffer_days,

        'planning_days': planning_days,

        'required_daily_hours': required_daily_hours,

        # ----------------------------------
        # REGISTROS
        # ----------------------------------

        'monthly_report_found': monthly_report_found,

        'last_record_date': last_record_date,

        # ----------------------------------
        # VALORES FORMATADOS
        # ----------------------------------

        'hours_goal_formatted': hours_goal_formatted,

        'monthly_hours_formatted': monthly_hours_formatted,

        'remaining_hours_formatted': remaining_hours_formatted,

        'required_daily_hours_formatted': (
            required_daily_hours_formatted
        ),

        # ----------------------------------
        # DADOS ENVIADOS AOS AGENTES
        # ----------------------------------

        'analysis_data': analysis_data,

        # ----------------------------------
        # RESULTADOS ORGANIZADOS
        # ----------------------------------

        'ai_results': ai_results,

        # ----------------------------------
        # OPORTUNIDADES SELECIONADAS
        # ----------------------------------

        'selected_opportunities': selected_opportunities,

        # ----------------------------------
        # RECOMENDAÇÕES MINISTERIAIS
        # ----------------------------------

        'selected_recommendations': selected_recommendations,

        # ----------------------------------
        # ORIENTAÇÕES BASEADAS NO DESEMPENHO
        # ----------------------------------

        'selected_performance_guidance': (
            selected_performance_guidance
        ),

        # ----------------------------------
        # ESTRATÉGIAS PARA IMPREVISTOS
        # ----------------------------------

        'selected_contingency_strategies': (
            selected_contingency_strategies
        ),

        # ----------------------------------
        # AÇÕES PRIORITÁRIAS
        # ----------------------------------

        'selected_priority_actions': (
            selected_priority_actions
        ),

        # ----------------------------------
        # RESULTADOS ORIGINAIS PARA DEPURAÇÃO
        # ----------------------------------

        'raw_ai_results': raw_ai_results,

        # ----------------------------------
        # MENSAGENS DA INTELIGÊNCIA ARTIFICIAL
        # ----------------------------------

        'ai_analysis': ai_analysis,

        'ai_suggestions': ai_suggestions,

        # ----------------------------------
        # ERROS
        # ----------------------------------

        'errors': errors,

    }

    return render(
        request,
        'testimony/planner/monthly_hours/planner_of_monthly_hours.html',
        context
    )
