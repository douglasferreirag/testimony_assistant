import logging

from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.shortcuts import render
from django.db.models import Count, Sum, Q
from django.utils import timezone

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.gemini_service import (
    generate_annual_hours_analysis
)


logger = logging.getLogger(__name__)


# ==================================
# CONVERTER MINUTOS EM HH:MM
# ==================================

def format_minutes(total_minutes):

    total_minutes = int(total_minutes)

    hours = total_minutes // 60

    minutes = total_minutes % 60

    return f'{hours:02d}:{minutes:02d}'


# ==================================
# ANÁLISE ANUAL DE HORAS
# ==================================

def analyze_of_annual_hours(request):

    today = timezone.localdate()

    # ==================================
    # ANO DE SERVIÇO ATUAL
    # ==================================

    current_service_year = (
        today.year if today.month < 9 else today.year + 1
    )

    selected_year = current_service_year

    hours_goal = Decimal('0.0')

    # ==================================
    # RESULTADOS INICIAIS
    # ==================================

    annual_hours = Decimal('0.0')

    annual_studies = 0

    remaining_hours = Decimal('0.0')

    completion_percentage = Decimal('0.0')

    days_remaining = 0

    required_daily_hours = Decimal('0.0')

    annual_report_found = False

    # ==================================
    # VALORES EM MINUTOS
    # ==================================

    annual_minutes = 0

    goal_minutes = 0

    remaining_minutes = 0

    required_daily_minutes = 0

    # ==================================
    # RESULTADOS FORMATADOS
    # ==================================

    annual_hours_formatted = '00:00'

    remaining_hours_formatted = '00:00'

    required_daily_hours_formatted = '00:00'

    hours_goal_formatted = '00:00'

    # ==================================
    # RESULTADOS DA IA
    # ==================================

    ai_analysis = None

    ai_suggestions = None

    analysis_data = None

    errors = []

    # ==================================
    # PROCESSAMENTO DO FORMULÁRIO
    # ==================================

    if request.method == 'POST':

        selected_year = request.POST.get('year')

        goal_input = request.POST.get('hours_goal')

        try:

            year = int(selected_year)

            hours_goal = Decimal(goal_input)

            if year < 1900 or year > current_service_year:
                raise ValueError

            if not hours_goal.is_finite() or hours_goal <= 0:
                raise ValueError

        except (ValueError, TypeError, InvalidOperation):

            errors.append(
                'Informe corretamente o ano e a meta anual de horas.'
            )

        else:

            # ==================================
            # PERÍODO DO ANO DE SERVIÇO
            # ==================================

            start_year = year - 1

            end_year = year

            start_date = date(start_year, 9, 1)

            end_date = date(end_year, 8, 31)

            # ==================================
            # META ANUAL EM MINUTOS
            # ==================================

            goal_minutes = int(
                (hours_goal * Decimal('60')).quantize(
                    Decimal('1'),
                    rounding=ROUND_HALF_UP
                )
            )

            hours_goal_formatted = format_minutes(
                goal_minutes
            )

            # ==================================
            # CONSULTA DOS RELATÓRIOS
            # ==================================

            annual_reports = MonthlyReport.objects.filter(

                Q(
                    date__gte=start_date,
                    date__lte=end_date
                )

            )

            # ==================================
            # CONSOLIDAÇÃO DOS REGISTROS
            # ==================================

            annual_totals = annual_reports.aggregate(

                total_studies=Sum('studies'),

                total_reports=Count('id')

            )

            annual_report_found = (
                annual_totals['total_reports'] > 0
            )

            annual_studies = (
                annual_totals['total_studies'] or 0
            )

            # ==================================
            # SOMA DAS DURAÇÕES EM MINUTOS
            # ==================================

            for report in annual_reports.only('hours_worked'):

                if report.hours_worked:

                    report_minutes = int(
                        report.hours_worked.total_seconds() // 60
                    )

                    annual_minutes += report_minutes

            # ==================================
            # CONVERSÃO PARA HORAS
            # ==================================

            annual_hours = (
                Decimal(annual_minutes) / Decimal('60')
            )

            annual_hours_formatted = format_minutes(
                annual_minutes
            )

            # ==================================
            # HORAS RESTANTES
            # ==================================

            remaining_minutes = max(
                goal_minutes - annual_minutes,
                0
            )

            remaining_hours = (
                Decimal(remaining_minutes) / Decimal('60')
            )

            remaining_hours_formatted = format_minutes(
                remaining_minutes
            )

            # ==================================
            # PERCENTUAL DA META
            # ==================================

            completion_percentage = (
                Decimal(annual_minutes) /
                Decimal(goal_minutes) * 100
            ).quantize(
                Decimal('0.01'),
                rounding=ROUND_HALF_UP
            )

            # ==================================
            # DIAS RESTANTES DO ANO DE SERVIÇO
            # ==================================

            if start_date <= today <= end_date:

                days_remaining = (
                    end_date - today
                ).days

            # ==================================
            # MÉDIA DIÁRIA NECESSÁRIA
            # ==================================

            if remaining_minutes > 0 and days_remaining > 0:

                required_daily_minutes = int(
                    (
                        Decimal(remaining_minutes) /
                        Decimal(days_remaining)
                    ).quantize(
                        Decimal('1'),
                        rounding=ROUND_HALF_UP
                    )
                )

            required_daily_hours = (
                Decimal(required_daily_minutes) /
                Decimal('60')
            )

            required_daily_hours_formatted = format_minutes(
                required_daily_minutes
            )

            # ==================================
            # DADOS PARA O GEMINI
            # ==================================

            analysis_data = {

                'year': year,

                'start_date': start_date.strftime('%d/%m/%Y'),

                'end_date': end_date.strftime('%d/%m/%Y'),

                'hours_goal': float(hours_goal),

                'hours_goal_formatted': hours_goal_formatted,

                'completed_hours': float(annual_hours),

                'completed_hours_formatted': annual_hours_formatted,

                'remaining_hours': float(remaining_hours),

                'remaining_hours_formatted': remaining_hours_formatted,

                'completion_percentage': float(
                    completion_percentage
                ),

                'days_remaining': days_remaining,

                'required_daily_hours': float(
                    required_daily_hours
                ),

                'required_daily_hours_formatted': (
                    required_daily_hours_formatted
                ),

                'annual_studies': annual_studies,

                'report_found': annual_report_found,

            }

            # ==================================
            # ANÁLISE ANUAL COM GEMINI
            # ==================================

            try:

                ai_result = generate_annual_hours_analysis(
                    analysis_data
                )

                ai_analysis = ai_result['analysis']

                ai_suggestions = ai_result['suggestions']

            except Exception:

                logger.exception(
                    'Erro ao gerar análise anual com Gemini.'
                )

                ai_analysis = (
                    'Não foi possível gerar o diagnóstico '
                    'com a inteligência artificial neste momento.'
                )

                ai_suggestions = (
                    'Os resultados numéricos da análise continuam '
                    'disponíveis. Tente gerar a análise novamente '
                    'mais tarde.'
                )

    # ==================================
    # CONTEXTO DO TEMPLATE
    # ==================================

    context = {

        'current_year': current_service_year,

        'selected_year': selected_year,

        'hours_goal': hours_goal,

        'hours_goal_formatted': hours_goal_formatted,

        'annual_hours': annual_hours,

        'annual_hours_formatted': annual_hours_formatted,

        'annual_studies': annual_studies,

        'remaining_hours': remaining_hours,

        'remaining_hours_formatted': remaining_hours_formatted,

        'completion_percentage': completion_percentage,

        'days_remaining': days_remaining,

        'required_daily_hours': required_daily_hours,

        'required_daily_hours_formatted': required_daily_hours_formatted,

        'annual_report_found': annual_report_found,

        'analysis_data': analysis_data,

        'ai_analysis': ai_analysis,

        'ai_suggestions': ai_suggestions,

        'errors': errors,

    }

    return render(
        request,
        'testimony/analyze/annual_hours/analyze_of_annual_hours.html',
        context
    )
