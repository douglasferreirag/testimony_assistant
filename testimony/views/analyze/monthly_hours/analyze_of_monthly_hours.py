from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from django.shortcuts import render
from django.db.models import Sum, Count

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.gemini_service import generate_hours_analysis


def analyze_of_monthly_hours(request):

    today = date.today()

    # ----------------------------------
    # PARÂMETROS INICIAIS
    # ----------------------------------

    selected_month = today.month

    selected_year = today.year

    analysis_type = 'monthly'

    hours_goal = Decimal('0.0')

    # ----------------------------------
    # RESULTADOS INICIAIS
    # ----------------------------------

    monthly_hours = Decimal('0.0')

    monthly_studies = 0

    remaining_hours = Decimal('0.0')

    completion_percentage = Decimal('0.0')

    days_remaining = 0

    required_daily_hours = Decimal('0.0')

    monthly_report_found = False

    # ----------------------------------
    # RESULTADOS DA IA
    # ----------------------------------

    ai_analysis = None

    ai_suggestions = None

    analysis_data = None

    errors = []

    # ----------------------------------
    # RECEBIMENTO DO FORMULÁRIO
    # ----------------------------------

    if request.method == 'POST':

        selected_month = request.POST.get('mes')

        selected_year = request.POST.get('ano')

        analysis_type = request.POST.get('tipo_analise')

        goal_input = request.POST.get('meta_horas')

        # ----------------------------------
        # VALIDAÇÃO
        # ----------------------------------

        try:

            year = int(selected_year)

            month = int(selected_month)

            hours_goal = Decimal(goal_input)

            if year < 1900 or year > today.year:
                raise ValueError

            if not hours_goal.is_finite() or hours_goal <= 0:
                raise ValueError

            if analysis_type != 'monthly':
                raise ValueError

            if month < 1 or month > 12:
                raise ValueError

            if year == today.year and month > today.month:
                raise ValueError

        except (ValueError, TypeError, InvalidOperation):

            errors.append(
                'Informe corretamente o mês, o ano e a meta de horas.'
            )

        else:

            # ==================================
            # RECUPERAÇÃO DOS REGISTROS MENSAIS
            # ==================================

            monthly_reports = MonthlyReport.objects.filter(
                month=month,
                year=year
            )

            # Consolidar todos os registros do mês
            monthly_totals = monthly_reports.aggregate(
                total_hours=Sum('hours'),
                total_studies=Sum('studies'),
                total_reports=Count('id')
            )

            # Verificar se existem registros
            monthly_report_found = (
                monthly_totals['total_reports'] > 0
            )

            # Somatório de todas as horas
            monthly_hours = (
                monthly_totals['total_hours']
                if monthly_totals['total_hours'] is not None
                else Decimal('0.0')
            )

            # Somatório de todos os estudos
            monthly_studies = (
                monthly_totals['total_studies'] or 0
            )

            # ==================================
            # COMPARAÇÃO COM A META
            # ==================================

            remaining_hours = max(
                hours_goal - monthly_hours,
                Decimal('0.0')
            )

            completion_percentage = (
                (monthly_hours / hours_goal) * 100
            ).quantize(Decimal('0.01'))

            # ==================================
            # CÁLCULO DOS DIAS RESTANTES
            # ==================================

            if month == 12:

                next_month = date(year + 1, 1, 1)

            else:

                next_month = date(year, month + 1, 1)

            month_end = next_month - timedelta(days=1)

            if today < month_end:

                days_remaining = (
                    month_end - today
                ).days

            # ==================================
            # HORAS NECESSÁRIAS POR DIA
            # ==================================

            if remaining_hours > 0 and days_remaining > 0:

                required_daily_hours = (
                    remaining_hours / days_remaining
                ).quantize(Decimal('0.01'))

            # ==================================
            # DADOS PARA A INTELIGÊNCIA ARTIFICIAL
            # ==================================

            analysis_data = {

                'analysis_type': 'monthly',

                'month': month,

                'year': year,

                'hours_goal': float(hours_goal),

                'completed_hours': float(monthly_hours),

                'remaining_hours': float(remaining_hours),

                'completion_percentage': float(
                    completion_percentage
                ),

                'days_remaining': days_remaining,

                'required_daily_hours': float(
                    required_daily_hours
                ),

                'monthly_studies': monthly_studies,

                'report_found': monthly_report_found,

            }

            # ==================================
            # ANÁLISE COM GEMINI
            # ==================================

            try:

                ai_result = generate_hours_analysis(
                    analysis_data
                )

                ai_analysis = ai_result.get('analysis')

                ai_suggestions = ai_result.get('suggestions')

            except Exception:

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

        'mes_atual': today.month,

        'ano_atual': today.year,

        'selected_month': selected_month,

        'selected_year': selected_year,

        'analysis_type': analysis_type,

        'hours_goal': hours_goal,

        'monthly_hours': monthly_hours,

        'monthly_studies': monthly_studies,

        'remaining_hours': remaining_hours,

        'completion_percentage': completion_percentage,

        'days_remaining': days_remaining,

        'required_daily_hours': required_daily_hours,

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