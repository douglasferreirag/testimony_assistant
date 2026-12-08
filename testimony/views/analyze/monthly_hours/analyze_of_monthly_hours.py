
import logging

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.shortcuts import render
from django.utils import timezone
from django.db.models import Sum, Count

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.gemini_service import (
    generate_monthly_hours_analysis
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


def analyze_of_monthly_hours(request):

    today = timezone.localdate()

    # ==================================
    # PARÂMETROS INICIAIS
    # ==================================

    selected_month = today.month
    selected_year = today.year

    hours_goal = Decimal('0.0')

    # ==================================
    # RESULTADOS INICIAIS
    # ==================================

    monthly_hours = Decimal('0.0')
    monthly_studies = 0

    remaining_hours = Decimal('0.0')

    completion_percentage = Decimal('0.0')

    days_remaining = 0

    required_daily_hours = Decimal('0.0')

    monthly_report_found = False

    # ==================================
    # VALORES EM MINUTOS
    # ==================================

    monthly_minutes = 0
    remaining_minutes = 0
    required_daily_minutes = 0

    # ==================================
    # RESULTADOS FORMATADOS
    # ==================================

    monthly_hours_formatted = '00:00'
    remaining_hours_formatted = '00:00'
    required_daily_hours_formatted = '00:00'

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

        selected_month = request.POST.get('mes')
        selected_year = request.POST.get('ano')

        goal_input = request.POST.get('meta_horas')

        try:

            year = int(selected_year)
            month = int(selected_month)

            hours_goal = Decimal(goal_input)

            if year < 1900 or year > today.year:
                raise ValueError

            if month < 1 or month > 12:
                raise ValueError

            if not hours_goal.is_finite() or hours_goal <= 0:
                raise ValueError

            if year == today.year and month > today.month:
                raise ValueError

        except (ValueError, TypeError, InvalidOperation):

            errors.append(
                'Informe corretamente o mês, o ano e a meta de horas.'
            )

        else:

            # ==================================
            # META CONVERTIDA PARA MINUTOS
            # ==================================

            goal_minutes = int(
                (hours_goal * Decimal('60')).quantize(
                    Decimal('1'),
                    rounding=ROUND_HALF_UP
                )
            )

            # ==================================
            # CONSULTA DOS RELATÓRIOS
            # ==================================

            monthly_reports = MonthlyReport.objects.filter(
                date__month=month,
                date__year=year
            )

            monthly_totals = monthly_reports.aggregate(

                total_studies=Sum('studies'),

                total_reports=Count('id')

            )

            monthly_report_found = (
                monthly_totals['total_reports'] > 0
            )

            # ==================================
            # SOMA DAS HORAS EM MINUTOS
            # ==================================

            for report in monthly_reports.only('hours_worked'):

                if report.hours_worked:

                    report_minutes = int(
                        report.hours_worked.total_seconds() // 60
                    )

                    monthly_minutes += report_minutes

            # ==================================
            # CONVERSÃO PARA HH:MM
            # ==================================

            monthly_hours_formatted = format_minutes(
                monthly_minutes
            )

            # ==================================
            # CONVERSÃO DECIMAL
            # APENAS PARA INDICADORES NUMÉRICOS
            # ==================================

            monthly_hours = (
                Decimal(monthly_minutes) / Decimal('60')
            )

            # ==================================
            # TOTAL DE ESTUDOS
            # ==================================

            monthly_studies = (
                monthly_totals['total_studies'] or 0
            )

            # ==================================
            # HORAS RESTANTES
            # ==================================

            remaining_minutes = max(
                goal_minutes - monthly_minutes,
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
                Decimal(monthly_minutes) /
                Decimal(goal_minutes) * 100
            ).quantize(
                Decimal('0.01'),
                rounding=ROUND_HALF_UP
            )

            # ==================================
            # DIAS RESTANTES
            # ==================================

            if month == 12:

                next_month = date(year + 1, 1, 1)

            else:

                next_month = date(year, month + 1, 1)

            month_end = next_month - timedelta(days=1)

            if date(year, month, 1) <= today <= month_end:

                days_remaining = (
                    month_end - today
                ).days

            # ==================================
            # HORAS NECESSÁRIAS POR DIA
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
            # DADOS PARA A INTELIGÊNCIA ARTIFICIAL
            # ==================================

            analysis_data = {

                'month': month,

                'year': year,

                'hours_goal': float(hours_goal),

                'hours_goal_formatted': format_minutes(
                    goal_minutes
                ),

                'completed_hours': float(monthly_hours),

                'completed_hours_formatted': monthly_hours_formatted,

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

                'monthly_studies': monthly_studies,

                'report_found': monthly_report_found,

            }

            # ==================================
            # ANÁLISE COM GEMINI
            # ==================================

            try:

                ai_result = generate_monthly_hours_analysis(
                    analysis_data
                )

                ai_analysis = ai_result['analysis']

                ai_suggestions = ai_result['suggestions']

            except Exception:

                logger.exception(
                    'Erro ao gerar análise mensal com Gemini.'
                )

                ai_analysis = (
                    'Não foi possível gerar o diagnóstico '
                    'com a inteligência artificial neste momento.'
                )

                ai_suggestions = (
                    'Os resultados numéricos continuam disponíveis. '
                    'Tente novamente mais tarde.'
                )

    # ==================================
    # CONTEXTO DO TEMPLATE
    # ==================================

    context = {

        'mes_atual': today.month,

        'ano_atual': today.year,

        'selected_month': selected_month,

        'selected_year': selected_year,

        'hours_goal': hours_goal,

        'monthly_hours': monthly_hours,

        'monthly_hours_formatted': monthly_hours_formatted,

        'monthly_studies': monthly_studies,

        'remaining_hours': remaining_hours,

        'remaining_hours_formatted': remaining_hours_formatted,

        'completion_percentage': completion_percentage,

        'days_remaining': days_remaining,

        'required_daily_hours': required_daily_hours,

        'required_daily_hours_formatted': required_daily_hours_formatted,

        'monthly_report_found': monthly_report_found,

        'analysis_data': analysis_data,

        'ai_analysis': ai_analysis,

        'ai_suggestions': ai_suggestions,

        'errors': errors,

    }

    return render(
        request,
        'testimony/analyze/monthly_hours/analyze_of_monthly_hours.html',
        context
    )
