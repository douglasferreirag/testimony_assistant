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


logger = logging.getLogger(__name__)


# ==================================
# FUNÇÕES AUXILIARES
# ==================================


def format_minutes(total_minutes):

    total_minutes = max(int(total_minutes), 0)

    hours = total_minutes // 60
    minutes = total_minutes % 60

    return f'{hours:02d}:{minutes:02d}'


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

    return max(
        (
            (end_date.year - start_date.year) * 12
            + end_date.month - start_date.month
        ) + 1,
        0
    )


def build_monthly_history(reports, start_date):

    """
    Organiza os registros mensais para
    disponibilizar o histórico aos agentes.
    """

    history = []

    current_month = start_date

    while current_month <= reports['end_date']:

        next_month = (
            date(
                current_month.year + 1,
                1,
                1
            )
            if current_month.month == 12
            else date(
                current_month.year,
                current_month.month + 1,
                1
            )
        )

        month_end = next_month.replace(day=1)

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

            'month_name': current_month.strftime('%B'),

            'hours': float(
                Decimal(total_minutes) / Decimal('60')
            ),

            'hours_formatted': format_minutes(
                total_minutes
            ),

            'studies': totals['total_studies'] or 0,

            'reports': totals['total_reports'] or 0

        })

        current_month = month_end

    return history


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

    # ==================================
    # RESULTADOS DOS AGENTES DE IA
    # ==================================

    ai_analysis = None

    ai_results = None

    raw_ai_results = None

    ai_suggestions = None

    analysis_data = None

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

            if not hours_goal.is_finite() or hours_goal <= 0:

                raise ValueError

        except (
            ValueError,
            TypeError,
            InvalidOperation
        ):

            errors.append(
                'Informe corretamente o ano de serviço e a meta anual de horas.'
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
            # COMPARAÇÃO COM A META
            # ==================================

            remaining_minutes = max(

                goal_minutes - total_minutes,

                0

            )

            remaining_hours = (
                Decimal(remaining_minutes) / Decimal('60')
            )

            completion_percentage = (

                Decimal(total_minutes) /
                Decimal(goal_minutes) *
                Decimal('100')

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

            if reference_date >= service_start:

                elapsed_months = count_months(
                    service_start,
                    reference_date.replace(day=1)
                )

            remaining_start = effective_start

            if reference_date < service_end:

                remaining_months = count_months(

                    remaining_start,

                    service_end

                )

            # ==================================
            # HORAS NECESSÁRIAS POR MÊS
            # ==================================

            required_monthly_minutes = 0

            if remaining_minutes > 0 and remaining_months > 0:

                required_monthly_minutes = int(

                    (

                        Decimal(remaining_minutes) /
                        Decimal(remaining_months)

                    ).quantize(

                        Decimal('1'),

                        rounding=ROUND_HALF_UP

                    )

                )

                required_monthly_hours = (

                    Decimal(required_monthly_minutes) /
                    Decimal('60')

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
            # DADOS PARA OS AGENTES DE IA
            # ==================================

            analysis_data = {

                'analysis_type': 'annual',

                'service_year': service_year,

                'year': service_year,

                'period': {

                    'start_date': service_start.strftime('%d/%m/%Y'),

                    'end_date': service_end.strftime('%d/%m/%Y'),

                    'reference_date': reference_date.strftime('%d/%m/%Y')

                },

                'today': today.strftime('%d/%m/%Y'),

                'current_month': today.month,

                'elapsed_months': elapsed_months,

                'remaining_months': remaining_months,

                'hours_goal': float(hours_goal),

                'hours_goal_formatted': hours_goal_formatted,

                'completed_hours': float(annual_hours),

                'completed_hours_formatted': annual_hours_formatted,

                'remaining_hours': float(remaining_hours),

                'remaining_hours_formatted': remaining_hours_formatted,

                'required_monthly_hours': float(
                    required_monthly_hours
                ),

                'required_monthly_hours_formatted': (
                    required_monthly_hours_formatted
                ),

                'completion_percentage': float(
                    completion_percentage
                ),

                'annual_studies': annual_studies,

                'report_found': annual_report_found,

                'last_record_date': (

                    last_record_date.strftime('%d/%m/%Y')

                    if last_record_date

                    else None

                ),

                'monthly_history': monthly_history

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

                raw_ai_results = coordinate_annual_planning(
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
                        'Não foi possível organizar os resultados dos agentes.'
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

        'ano_atual': current_service_year,

        'selected_year': selected_year,

        'analysis_type': analysis_type,

        'hours_goal': hours_goal,

        'annual_hours': annual_hours,

        'annual_studies': annual_studies,

        'remaining_hours': remaining_hours,

        'completion_percentage': completion_percentage,

        'elapsed_months': elapsed_months,

        'remaining_months': remaining_months,

        'required_monthly_hours': required_monthly_hours,

        'annual_report_found': annual_report_found,

        'last_record_date': last_record_date,

        # Período do ano de serviço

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

        # Valores formatados

        'hours_goal_formatted': hours_goal_formatted,

        'annual_hours_formatted': annual_hours_formatted,

        'remaining_hours_formatted': remaining_hours_formatted,

        'required_monthly_hours_formatted': (
            required_monthly_hours_formatted
        ),

        # Dados enviados aos agentes

        'analysis_data': analysis_data,

        # Resultados organizados

        'ai_results': ai_results,

        # Resultados originais

        'raw_ai_results': raw_ai_results,

        # Mensagens da IA

        'ai_analysis': ai_analysis,

        'ai_suggestions': ai_suggestions,

        'errors': errors

    }

    return render(

        request,

        'testimony/planner/annual_hours/planner_of_annual_hours.html',

        context

    )