import logging

from datetime import date

from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_HALF_UP
)

from django.shortcuts import render
from django.db.models import Sum, Count, Max
from django.utils import timezone

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.agents.planner.annual.cordinators.annual_planning_coordinator import (
    coordinate_annual_planning
)

from testimony.services.agents.planner.annual.presenters.annual_planning_presenter import (
    present_annual_planning
)

from testimony.services.annual_history_service import (
    get_previous_annual_strategies,
    save_annual_strategy
)


logger = logging.getLogger(__name__)


# ==================================
# CONFIGURAÇÕES DO PLANEJAMENTO
# ==================================

MONTHLY_REFERENCE_MINUTES = 50 * 60


# ==================================
# NOMES DOS MESES
# ==================================

MONTH_NAMES = {

    1: 'Janeiro',
    2: 'Fevereiro',
    3: 'Março',
    4: 'Abril',
    5: 'Maio',
    6: 'Junho',
    7: 'Julho',
    8: 'Agosto',
    9: 'Setembro',
    10: 'Outubro',
    11: 'Novembro',
    12: 'Dezembro'

}


# ==================================
# FUNÇÕES AUXILIARES
# ==================================


def format_minutes(total_minutes):

    total_minutes = max(int(total_minutes), 0)

    hours = total_minutes // 60

    minutes = total_minutes % 60

    return f'{hours:02d}:{minutes:02d}'


def format_signed_minutes(total_minutes):

    """
    Formata valores positivos e negativos
    sem perder o sinal do ajuste.
    """

    total_minutes = int(total_minutes)

    sign = '-' if total_minutes < 0 else '+'

    absolute_minutes = abs(total_minutes)

    hours = absolute_minutes // 60

    minutes = absolute_minutes % 60

    return f'{sign}{hours:02d}:{minutes:02d}'


def get_month_name(month):

    return MONTH_NAMES.get(
        month,
        ''
    )


def get_month_label(month, year):

    return (
        f'{get_month_name(month)}/{year}'
    )


def get_service_year_dates(service_year):

    """
    O ano de serviço começa em setembro
    e termina em agosto do ano seguinte.
    """

    start_date = date(service_year - 1, 9, 1)

    end_date = date(service_year, 8, 31)

    return start_date, end_date


def get_service_year(today):

    """
    Identifica o ano de serviço atual.
    """

    if today.month >= 9:

        return today.year + 1

    return today.year


def count_months(start_date, end_date):

    """
    Calcula a quantidade de meses entre
    duas datas, incluindo os meses inicial
    e final.
    """

    if start_date > end_date:

        return 0

    return max(

        (
            (end_date.year - start_date.year) * 12
            + end_date.month - start_date.month
        ) + 1,

        0

    )


def get_next_month(current_month):

    """
    Retorna o primeiro dia do mês seguinte.
    """

    if current_month.month == 12:

        return date(
            current_month.year + 1,
            1,
            1
        )

    return date(
        current_month.year,
        current_month.month + 1,
        1
    )


# ==================================
# REDISTRIBUIÇÃO MATEMÁTICA
# ==================================


def distribute_remaining_hours(
    remaining_minutes,
    planning_months
):

    """
    Redistribui matematicamente as horas
    restantes da meta anual entre os meses
    disponíveis.

    REGRAS:

    1. O Django realiza todos os cálculos.

    2. A distribuição considera o saldo real
       de horas restantes.

    3. O mês atual também participa da distribuição.

    4. Os meses futuros recebem sua respectiva meta.

    5. Os minutos excedentes são distribuídos
       entre os primeiros meses.

    6. A soma de todas as metas corresponde
       exatamente ao saldo restante.

    7. Nenhum agente de IA poderá modificar
       esses valores.

    IMPORTANTE:

    planned_hours representa as horas adicionais
    que precisam ser realizadas em cada mês.

    No mês atual, não representa o total de horas
    do mês, pois parte delas já pode ter sido
    realizada.
    """

    remaining_minutes = max(
        int(remaining_minutes),
        0
    )

    if not planning_months:

        if remaining_minutes > 0:

            raise ValueError(
                'Existem horas restantes, mas não existem '
                'meses disponíveis para planejamento.'
            )

        return []

    remaining_months = len(planning_months)

    base_minutes, remainder = divmod(

        remaining_minutes,

        remaining_months

    )

    distribution = []

    for index, month_data in enumerate(planning_months):

        # ==================================
        # DISTRIBUIÇÃO DOS MINUTOS
        # ==================================

        planned_minutes = base_minutes

        if index < remainder:

            planned_minutes += 1

        # ==================================
        # FORMATAÇÃO
        # ==================================

        planned_hours = format_minutes(
            planned_minutes
        )

        # ==================================
        # IDENTIFICAÇÃO DO MÊS
        # ==================================

        month_label = get_month_label(

            month_data['month'],

            month_data['year']

        )

        # ==================================
        # REGISTRO DA META MENSAL
        # ==================================

        distribution.append({

            'month': month_label,

            'month_number': month_data['month'],

            'year': month_data['year'],

            'month_name': get_month_name(
                month_data['month']
            ),

            'reference': month_data['reference'],

            'status': (

                'IN_PROGRESS'

                if month_data['is_current_month']

                else 'PENDING'

            ),

            'is_current_month': (
                month_data['is_current_month']
            ),

            # ------------------------------
            # CAMPOS OFICIAIS
            # ------------------------------

            'planned_minutes': planned_minutes,

            'planned_hours': planned_hours,

            # ------------------------------
            # COMPATIBILIDADE
            # COM CÓDIGOS ANTERIORES
            # ------------------------------

            'target_minutes': planned_minutes,

            'target_hours': planned_hours,

            # ------------------------------
            # INFORMAÇÕES ADICIONAIS
            # ------------------------------

            'target_type': 'ADDITIONAL_HOURS',

            'description': (

                'Horas adicionais necessárias '
                'para alcançar a meta anual.'

            )

        })

    # ==================================
    # VALIDAÇÃO MATEMÁTICA
    # ==================================

    distributed_minutes = sum(

        item['planned_minutes']

        for item in distribution

    )

    if distributed_minutes != remaining_minutes:

        raise ValueError(

            'A distribuição mensal não corresponde '
            'ao saldo restante da meta anual. '

            f'Saldo: {remaining_minutes} minutos. '

            f'Distribuído: {distributed_minutes} minutos.'

        )

    return distribution


# ==================================
# HISTÓRICO MENSAL
# ==================================


def build_monthly_history(reports, start_date):

    """
    Organiza os registros mensais.

    Os meses sem registros também aparecem
    com valores zerados.

    As horas são consolidadas em minutos.
    """

    history = []

    current_month = start_date.replace(day=1)

    while current_month <= reports['end_date']:

        month_reports = reports['query'].filter(

            date__year=current_month.year,

            date__month=current_month.month

        )

        total_minutes = 0

        for report in month_reports.only('hours_worked'):

            if report.hours_worked:

                total_minutes += int(

                    report.hours_worked.total_seconds() // 60

                )

        totals = month_reports.aggregate(

            total_studies=Sum('studies'),

            total_reports=Count('id')

        )

        history.append({

            'month': current_month.month,

            'year': current_month.year,

            'month_name': get_month_name(
                current_month.month
            ),

            'month_label': get_month_label(

                current_month.month,

                current_month.year

            ),

            'hours': float(

                Decimal(total_minutes) / Decimal('60')

            ),

            'hours_minutes': total_minutes,

            'hours_formatted': format_minutes(
                total_minutes
            ),

            'studies': totals['total_studies'] or 0,

            'reports': totals['total_reports'] or 0

        })

        current_month = get_next_month(current_month)

    return history


# ==================================
# AJUSTES MENSAIS ADAPTATIVOS
# ==================================


def build_monthly_adjustments(
    monthly_history,
    today,
    service_end
):

    """
    Compara as horas realizadas em cada mês
    com a referência inicial de 50:00.

    Regras:

    - Meses encerrados geram ajustes definitivos.
    - Mês atual gera somente informação provisória.
    - Meses futuros não geram ajustes.
    - Déficits e excedentes são acumulados.

    Esta análise é histórica e informativa.

    A redistribuição efetiva das metas futuras
    é realizada pela função distribute_remaining_hours.
    """

    adjustments = []

    accumulated_adjustment = 0

    current_month = date(
        today.year,
        today.month,
        1
    )

    service_year_finished = today > service_end

    for item in monthly_history:

        month_start = date(
            item['year'],
            item['month'],
            1
        )

        actual_minutes = item['hours_minutes']

        is_current_month = (
            month_start == current_month
            and not service_year_finished
        )

        is_completed = (
            month_start < current_month
            or service_year_finished
        )

        adjustment_minutes = None

        if is_completed:

            adjustment_minutes = (

                actual_minutes - MONTHLY_REFERENCE_MINUTES

            )

            accumulated_adjustment += adjustment_minutes

            status = 'COMPLETED'

        elif is_current_month:

            status = 'IN_PROGRESS'

        else:

            status = 'PENDING'

        adjustments.append({

            'month': item['month'],

            'year': item['year'],

            'month_name': item['month_name'],

            'month_label': item['month_label'],

            'reference': (

                f"{item['month']:02d}/{item['year']}"

            ),

            'status': status,

            'reference_hours': '50:00',

            'actual_hours': item['hours_formatted'],

            'actual_minutes': actual_minutes,

            'adjustment_minutes': adjustment_minutes,

            'adjustment_formatted': (

                format_signed_minutes(adjustment_minutes)

                if adjustment_minutes is not None

                else None

            ),

            'counts_toward_accumulated_adjustment': is_completed

        })

    # ==================================
    # INTERPRETAÇÃO DO SALDO ACUMULADO
    # ==================================

    if accumulated_adjustment < 0:

        adjustment_status = 'DEFICIT'

    elif accumulated_adjustment > 0:

        adjustment_status = 'SURPLUS'

    else:

        adjustment_status = 'BALANCED'

    return {

        'reference_hours': '50:00',

        'reference_minutes': MONTHLY_REFERENCE_MINUTES,

        'monthly_adjustments': adjustments,

        'accumulated_adjustment_minutes': accumulated_adjustment,

        'accumulated_adjustment_formatted': (

            format_signed_minutes(accumulated_adjustment)

        ),

        'adjustment_status': adjustment_status,

        'completed_months_count': sum(

            1 for item in adjustments

            if item['status'] == 'COMPLETED'

        ),

        'in_progress_months_count': sum(

            1 for item in adjustments

            if item['status'] == 'IN_PROGRESS'

        ),

        'pending_months_count': sum(

            1 for item in adjustments

            if item['status'] == 'PENDING'

        ),

        'calculation_rule': (

            'Análise histórica: horas realizadas '
            '- referência mensal de 50:00. '
            'A redistribuição da meta anual é '
            'calculada separadamente pelo Django.'

        )

    }


# ==================================
# MESES DISPONÍVEIS PARA PLANEJAMENTO
# ==================================


def build_planning_months(
    start_date,
    end_date,
    today
):

    """
    Cria a relação dos meses disponíveis
    para o planejamento.

    Inclui o mês atual e os meses futuros.

    Não inclui meses já encerrados.
    """

    planning_months = []

    current_month = start_date.replace(day=1)

    today_month = date(
        today.year,
        today.month,
        1
    )

    while current_month <= end_date:

        is_current_month = (
            current_month == today_month
        )

        planning_months.append({

            'month': current_month.month,

            'year': current_month.year,

            'month_name': get_month_name(
                current_month.month
            ),

            'month_label': get_month_label(

                current_month.month,

                current_month.year

            ),

            'reference': current_month.strftime('%m/%Y'),

            'is_current_month': is_current_month,

            'status': (

                'IN_PROGRESS'

                if is_current_month

                else 'PENDING'

            )

        })

        current_month = get_next_month(current_month)

    return planning_months


# ==================================
# VIEW
# PLANEJAMENTO ANUAL DE HORAS
# ==================================


def planner_of_annual_hours(request):

    today = timezone.localdate()

    current_service_year = get_service_year(today)

    # ==================================
    # PARÂMETROS INICIAIS
    # ==================================

    selected_year = current_service_year

    analysis_type = 'annual'

    hours_goal = Decimal('0.0')

    # ==================================
    # RESULTADOS DO BANCO DE DADOS
    # ==================================

    annual_hours = Decimal('0.0')

    annual_studies = 0

    remaining_hours = Decimal('0.0')

    completion_percentage = Decimal('0.0')

    annual_report_found = False

    last_record_date = None

    # ==================================
    # RESULTADOS FORMATADOS
    # ==================================

    hours_goal_formatted = '00:00'

    annual_hours_formatted = '00:00'

    remaining_hours_formatted = '00:00'

    required_monthly_hours_formatted = '00:00'

    # ==================================
    # DADOS DO PLANEJAMENTO
    # ==================================

    elapsed_months = 0

    remaining_months = 0

    required_monthly_hours = Decimal('0.0')

    required_monthly_minutes = 0

    planning_months = []

    monthly_history = []

    monthly_reference = {}

    monthly_targets = []

    # ==================================
    # RESULTADOS DOS AGENTES DE IA
    # ==================================

    ai_analysis = None

    ai_results = None

    raw_ai_results = None

    ai_suggestions = None

    analysis_data = None

    # Histórico das estratégias anuais anteriores.
    previous_strategies = []

    # Indica se a estratégia gerada foi registrada no histórico.
    history_saved = False

    errors = []

    # ==================================
    # RECEBIMENTO DO FORMULÁRIO
    # ==================================

    if request.method == 'POST':

        selected_year = request.POST.get('ano')

        goal_input = request.POST.get('meta_horas')

        # ==================================
        # VALIDAÇÃO DOS PARÂMETROS
        # ==================================

        try:

            service_year = int(selected_year)

            hours_goal = Decimal(str(goal_input))

            if (

                service_year < 1900

                or service_year > current_service_year

            ):

                raise ValueError

            if (

                not hours_goal.is_finite()

                or hours_goal <= 0

            ):

                raise ValueError

        except (

            ValueError,

            TypeError,

            InvalidOperation

        ):

            errors.append(

                'Informe corretamente o ano de serviço '
                'e a meta anual de horas.'

            )

        else:

            selected_year = service_year

            # ==================================
            # IDENTIFICAÇÃO DO PERÍODO
            # ==================================

            service_start, service_end = get_service_year_dates(

                service_year

            )

            reference_date = min(

                today,

                service_end

            )

            # ==================================
            # CONSULTA DOS REGISTROS ANUAIS
            # ==================================

            reports_query = MonthlyReport.objects.filter(

                date__gte=service_start,

                date__lte=reference_date

            )

            # ==================================
            # CONSOLIDAÇÃO DOS REGISTROS
            # ==================================

            annual_totals = reports_query.aggregate(

                total_studies=Sum('studies'),

                total_reports=Count('id'),

                latest_record=Max('date')

            )

            annual_report_found = (

                annual_totals['total_reports'] > 0

            )

            annual_studies = (

                annual_totals['total_studies'] or 0

            )

            last_record_date = annual_totals['latest_record']

            # ==================================
            # SOMA DAS HORAS EM MINUTOS
            # ==================================

            total_minutes = 0

            for report in reports_query.only('hours_worked'):

                if report.hours_worked:

                    report_minutes = int(

                        report.hours_worked.total_seconds() // 60

                    )

                    total_minutes += report_minutes

            # ==================================
            # CONVERSÃO DOS RESULTADOS
            # ==================================

            annual_hours = (

                Decimal(total_minutes) / Decimal('60')

            )

            goal_minutes = int(

                (

                    hours_goal * Decimal('60')

                ).quantize(

                    Decimal('1'),

                    rounding=ROUND_HALF_UP

                )

            )

            # ==================================
            # COMPARAÇÃO COM A META ANUAL
            # ==================================

            remaining_minutes = max(

                goal_minutes - total_minutes,

                0

            )

            remaining_hours = (

                Decimal(remaining_minutes) / Decimal('60')

            )

            if goal_minutes > 0:

                completion_percentage = (

                    Decimal(total_minutes)

                    / Decimal(goal_minutes)

                    * Decimal('100')

                ).quantize(

                    Decimal('0.01')

                )

            # ==================================
            # IDENTIFICAÇÃO DOS MESES
            # ==================================

            current_service_month = date(

                today.year,

                today.month,

                1

            )

            effective_start = max(

                service_start,

                current_service_month

            )

            # ==================================
            # MESES TRANSCORRIDOS
            # ==================================

            if reference_date >= service_start:

                elapsed_months = count_months(

                    service_start,

                    reference_date.replace(day=1)

                )

            # ==================================
            # MESES DISPONÍVEIS
            # ==================================

            planning_months = build_planning_months(

                effective_start,

                service_end,

                today

            )

            remaining_months = len(planning_months)

            # ==================================
            # DISTRIBUIÇÃO MATEMÁTICA OFICIAL
            # ==================================

            monthly_targets = distribute_remaining_hours(

                remaining_minutes,

                planning_months

            )

            # ==================================
            # VALIDAÇÃO DA DISTRIBUIÇÃO
            # ==================================

            distributed_minutes = sum(

                item['planned_minutes']

                for item in monthly_targets

            )

            if distributed_minutes != remaining_minutes:

                raise ValueError(

                    'A soma das metas mensais não corresponde '
                    'às horas restantes da meta anual.'

                )

            # ==================================
            # HORAS MENSAIS DE REFERÊNCIA
            # ==================================

            if (

                remaining_minutes > 0

                and remaining_months > 0

            ):

                required_monthly_minutes = (

                    remaining_minutes // remaining_months

                )

                required_monthly_hours = (

                    Decimal(remaining_minutes)

                    / Decimal(remaining_months)

                    / Decimal('60')

                )

            # ==================================
            # FORMATAÇÃO DOS RESULTADOS
            # ==================================

            hours_goal_formatted = format_minutes(

                goal_minutes

            )

            annual_hours_formatted = format_minutes(

                total_minutes

            )

            remaining_hours_formatted = format_minutes(

                remaining_minutes

            )

            required_monthly_hours_formatted = format_minutes(

                required_monthly_minutes

            )

            # ==================================
            # HISTÓRICO MENSAL
            # ==================================

            history_data = {

                'query': reports_query,

                'end_date': reference_date

            }

            monthly_history = build_monthly_history(

                history_data,

                service_start

            )

            # ==================================
            # CÁLCULO ADAPTATIVO HISTÓRICO
            # ==================================

            monthly_reference = build_monthly_adjustments(

                monthly_history,

                today,

                service_end

            )

            # ==================================
            # DADOS PARA OS AGENTES DE IA
            # ==================================

            analysis_data = {

                # ------------------------------
                # IDENTIFICAÇÃO
                # ------------------------------

                'analysis_type': 'annual',

                'service_year': service_year,

                'year': service_year,

                # ------------------------------
                # PERÍODO
                # ------------------------------

                'period': {

                    'start_date': service_start.strftime('%d/%m/%Y'),

                    'end_date': service_end.strftime('%d/%m/%Y'),

                    'reference_date': reference_date.strftime('%d/%m/%Y')

                },

                'today': today.strftime('%d/%m/%Y'),

                'current_month': today.month,

                # ------------------------------
                # MESES
                # ------------------------------

                'elapsed_months': elapsed_months,

                'remaining_months': remaining_months,

                'planning_months': planning_months,

                # ------------------------------
                # META ANUAL
                # ------------------------------

                'hours_goal': float(hours_goal),

                'hours_goal_minutes': goal_minutes,

                'hours_goal_formatted': hours_goal_formatted,

                # ------------------------------
                # DESEMPENHO ANUAL
                # ------------------------------

                'completed_hours': float(annual_hours),

                'completed_minutes': total_minutes,

                'completed_hours_formatted': annual_hours_formatted,

                'annual_studies': annual_studies,

                'report_found': annual_report_found,

                'last_record_date': (

                    last_record_date.strftime('%d/%m/%Y')

                    if last_record_date

                    else None

                ),

                # ------------------------------
                # SALDO DA META ANUAL
                # ------------------------------

                'remaining_hours': float(remaining_hours),

                'remaining_hours_formatted': remaining_hours_formatted,

                'remaining_minutes': remaining_minutes,

                # ------------------------------
                # REFERÊNCIA MATEMÁTICA
                # ------------------------------

                'required_monthly_hours': float(

                    required_monthly_hours

                ),

                'required_monthly_minutes': required_monthly_minutes,

                'required_monthly_hours_formatted': (

                    required_monthly_hours_formatted

                ),

                'monthly_average_is_reference_only': True,

                # ------------------------------
                # REFERÊNCIA MENSAL ADAPTATIVA
                # ------------------------------

                'monthly_reference': monthly_reference,

                # ------------------------------
                # REDISTRIBUIÇÃO MATEMÁTICA
                # ------------------------------

                'distribution_type': 'dynamic',

                'monthly_targets': monthly_targets,

                'distribution_summary': {

                    'total_remaining_minutes': remaining_minutes,

                    'total_remaining_formatted': (

                        remaining_hours_formatted

                    ),

                    'months_available': remaining_months,

                    'distributed_minutes': distributed_minutes,

                    'distribution_valid': (

                        distributed_minutes == remaining_minutes

                    ),

                    'distribution_rule': (

                        'As horas restantes são distribuídas '
                        'igualmente entre os meses disponíveis. '
                        'Os minutos excedentes são atribuídos '
                        'aos primeiros meses.'

                    )

                },

                # ------------------------------
                # PERCENTUAL
                # ------------------------------

                'completion_percentage': float(

                    completion_percentage

                ),

                # ------------------------------
                # HISTÓRICO MENSAL
                # ------------------------------

                'monthly_history': monthly_history,

                # ------------------------------
                # ORIENTAÇÕES DO PLANEJAMENTO
                # ------------------------------

                'planning_guidelines': {

                    'distribution_type': 'dynamic',

                    'initial_monthly_reference': '50:00',

                    'initial_monthly_reference_minutes': (

                        MONTHLY_REFERENCE_MINUTES

                    ),

                    'require_uniform_distribution': False,

                    'consider_monthly_history': True,

                    'consider_performance_regularity': True,

                    'consider_remaining_hours': True,

                    'consider_remaining_months': True,

                    'consider_accumulated_adjustments': True,

                    'preserve_completed_hours': True,

                    'preserve_annual_goal': True,

                    'avoid_artificial_targets': True,

                    'current_month_is_provisional': True,

                    'django_calculates_distribution': True,

                    'gemini_interprets_distribution': True,

                    'target_type': 'ADDITIONAL_HOURS',

                    'focus': (

                        'Interpretar a distribuição matemática '
                        'das horas restantes, calculada pelo Django. '
                        'A referência inicial de 50:00 horas deve '
                        'ser considerada apenas como parâmetro '
                        'histórico de planejamento. As metas mensais '
                        'redistribuídas devem ser preservadas '
                        'integralmente. O Gemini não deve recalcular '
                        'nem modificar os minutos ou as horas '
                        'definidos pelo Django. Deve concentrar-se '
                        'na organização estratégica, na regularidade '
                        'e na viabilidade da execução.'

                    )

                }

            }

            # ==================================
            # COORDENAÇÃO DOS AGENTES DE IA
            # ==================================

            try:

                logger.info(

                    'Iniciando coordenador de planejamento anual: '

                    'ano de serviço=%s',

                    service_year

                )

                logger.info(

                    'Saldo restante: %s minutos.',

                    remaining_minutes

                )

                logger.info(

                    'Metas mensais: %s.',

                    monthly_targets

                )

                # ==================================
                # RECUPERAÇÃO DO HISTÓRICO ESTRATÉGICO
                # ==================================

                try:

                    previous_strategies = get_previous_annual_strategies(
                        service_year=service_year,
                        limit=5
                    )

                    if not isinstance(previous_strategies, list):

                        logger.warning(
                            'O histórico anual retornou um formato inválido. '
                            'A geração continuará sem histórico.'
                        )

                        previous_strategies = []

                except Exception:

                    logger.exception(
                        'Não foi possível recuperar o histórico anual. '
                        'A geração continuará sem histórico.'
                    )

                    previous_strategies = []

                # ==================================
                # EXECUÇÃO DOS AGENTES
                # ==================================

                raw_ai_results = coordinate_annual_planning(

                    analysis_data,

                    previous_strategies=previous_strategies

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

                strategy_result = presenter_input.get('strategy')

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

                ai_results = present_annual_planning(

                    presenter_input

                )

                if not isinstance(ai_results, dict):

                    raise ValueError(

                        'Não foi possível organizar os resultados '
                        'dos agentes.'

                    )

                # ==================================
                # PRESERVAÇÃO DAS METAS OFICIAIS
                # ==================================

                ai_results['monthly_targets'] = monthly_targets

                ai_results['distribution_summary'] = (

                    analysis_data['distribution_summary']

                )

                # ==================================
                # SALVAMENTO DA NOVA ESTRATÉGIA
                # ==================================

                # O histórico é complementar. Uma falha ao salvar
                # não deve invalidar o planejamento já gerado.
                try:

                    save_annual_strategy(

                        service_year=service_year,

                        strategy_result=strategy_result,

                        generation_id=raw_ai_results.get('generation_id')

                    )

                    history_saved = True

                    logger.info(
                        'Estratégia anual salva no histórico. Ano de serviço=%s',
                        service_year
                    )

                except Exception:

                    logger.exception(
                        'Não foi possível salvar a estratégia anual no histórico. '
                        'O planejamento será mantido.'
                    )

                # ==================================
                # MENSAGEM DE SUCESSO
                # ==================================

                ai_analysis = (

                    'Planejamento anual elaborado por múltiplos '

                    'agentes de inteligência artificial.'

                )

                logger.info(

                    'Planejamento anual concluído com sucesso.'

                )

            except Exception:

                logger.exception(

                    'Erro ao executar coordenador de planejamento anual.'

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

    # ==================================
    # CONTEXTO DO TEMPLATE
    # ==================================

    context = {

        # ------------------------------
        # PARÂMETROS
        # ------------------------------

        'ano_atual': current_service_year,

        'selected_year': selected_year,

        'analysis_type': analysis_type,

        'hours_goal': hours_goal,

        # ------------------------------
        # RESULTADOS ANUAIS
        # ------------------------------

        'annual_hours': annual_hours,

        'annual_studies': annual_studies,

        'remaining_hours': remaining_hours,

        'completion_percentage': completion_percentage,

        'elapsed_months': elapsed_months,

        'remaining_months': remaining_months,

        'required_monthly_hours': required_monthly_hours,

        'annual_report_found': annual_report_found,

        'last_record_date': last_record_date,

        # ------------------------------
        # PERÍODO DO ANO DE SERVIÇO
        # ------------------------------

        'service_start': (

            get_service_year_dates(int(selected_year))[0]

            if str(selected_year).isdigit()

            else None

        ),

        'service_end': (

            get_service_year_dates(int(selected_year))[1]

            if str(selected_year).isdigit()

            else None

        ),

        # ------------------------------
        # VALORES FORMATADOS
        # ------------------------------

        'hours_goal_formatted': hours_goal_formatted,

        'annual_hours_formatted': annual_hours_formatted,

        'remaining_hours_formatted': remaining_hours_formatted,

        'required_monthly_hours_formatted': (

            required_monthly_hours_formatted

        ),

        # ------------------------------
        # HISTÓRICO E DISTRIBUIÇÃO
        # ------------------------------

        'monthly_history': monthly_history,

        'planning_months': planning_months,

        'monthly_reference': monthly_reference,

        'monthly_targets': monthly_targets,

        # ------------------------------
        # RESUMO DA DISTRIBUIÇÃO
        # ------------------------------

        'distribution_summary': (

            analysis_data.get('distribution_summary')

            if analysis_data

            else None

        ),

        # ------------------------------
        # DADOS ENVIADOS AOS AGENTES
        # ------------------------------

        'analysis_data': analysis_data,

        # ------------------------------
        # HISTÓRICO DE ESTRATÉGIAS
        # ------------------------------

        'previous_strategies': previous_strategies,

        'history_saved': history_saved,

        # ------------------------------
        # RESULTADOS ORGANIZADOS
        # ------------------------------

        'ai_results': ai_results,

        # ------------------------------
        # RESULTADOS ORIGINAIS
        # ------------------------------

        'raw_ai_results': raw_ai_results,

        # ------------------------------
        # MENSAGENS DA IA
        # ------------------------------

        'ai_analysis': ai_analysis,

        'ai_suggestions': ai_suggestions,

        # ------------------------------
        # ERROS
        # ------------------------------

        'errors': errors

    }

    return render(

        request,

        'testimony/planner/annual_hours/planner_of_annual_hours.html',

        context

    )