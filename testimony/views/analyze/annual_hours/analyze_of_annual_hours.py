from datetime import date
from decimal import Decimal, InvalidOperation

from django.shortcuts import render
from django.db.models import Sum, Count, Q

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.gemini_service import generate_hours_analysis


def analyze_of_annual_hours(request):

    today = date.today()

    # ----------------------------------
    # PARÂMETROS INICIAIS
    # ----------------------------------

    current_service_year = (
        today.year if today.month < 9 else today.year + 1
    )

    selected_year = current_service_year
    analysis_type = 'annual'

    hours_goal = Decimal('0.0')

    # ----------------------------------
    # RESULTADOS INICIAIS
    # ----------------------------------

    annual_hours = Decimal('0.0')
    annual_studies = 0

    remaining_hours = Decimal('0.0')
    completion_percentage = Decimal('0.0')

    days_remaining = 0
    required_daily_hours = Decimal('0.0')

    annual_report_found = False

    # ----------------------------------
    # RESULTADOS DA IA
    # ----------------------------------

    ai_analysis = None
    ai_suggestions = None

    analysis_data = None

    errors = []

    # ----------------------------------
    # PROCESSAMENTO DO FORMULÁRIO
    # ----------------------------------

    if request.method == 'POST':

        selected_year = request.POST.get('year')
        analysis_type = request.POST.get('analysis_type')
        goal_input = request.POST.get('hours_goal')

        try:

            year = int(selected_year)
            hours_goal = Decimal(goal_input)

            if year < 1900 or year > current_service_year:
                raise ValueError

            if not hours_goal.is_finite() or hours_goal <= 0:
                raise ValueError

            if analysis_type != 'annual':
                raise ValueError

        except (ValueError, TypeError, InvalidOperation):

            errors.append(
                'Informe corretamente o ano e a meta anual de horas.'
            )

        else:

            # ----------------------------------
            # PERÍODO DO ANO DE SERVIÇO
            # ----------------------------------

            start_year = year - 1
            end_year = year

            start_date = date(start_year, 9, 1)
            end_date = date(end_year, 8, 31)

            # ----------------------------------
            # CONSULTA DOS REGISTROS
            # ----------------------------------

            annual_reports = MonthlyReport.objects.filter(
                Q(
                    year=start_year,
                    month__gte=9,
                    month__lte=12
                ) |
                Q(
                    year=end_year,
                    month__gte=1,
                    month__lte=8
                )
            )

            # ----------------------------------
            # CONSOLIDAÇÃO DOS REGISTROS
            # ----------------------------------

            annual_totals = annual_reports.aggregate(
                total_hours=Sum('hours'),
                total_studies=Sum('studies'),
                total_reports=Count('id')
            )

            annual_report_found = (
                annual_totals['total_reports'] > 0
            )

            annual_hours = (
                annual_totals['total_hours']
                if annual_totals['total_hours'] is not None
                else Decimal('0.0')
            )

            annual_studies = (
                annual_totals['total_studies'] or 0
            )

            # ----------------------------------
            # COMPARAÇÃO COM A META
            # ----------------------------------

            remaining_hours = max(
                hours_goal - annual_hours,
                Decimal('0.0')
            )

            completion_percentage = (
                (annual_hours / hours_goal) * 100
            ).quantize(Decimal('0.01'))

            # ----------------------------------
            # CÁLCULO DOS DIAS RESTANTES
            # ----------------------------------

            if start_date <= today <= end_date:

                days_remaining = (
                    end_date - today
                ).days

            # ----------------------------------
            # HORAS DIÁRIAS NECESSÁRIAS
            # ----------------------------------

            if remaining_hours > 0 and days_remaining > 0:

                required_daily_hours = (
                    remaining_hours / days_remaining
                ).quantize(Decimal('0.01'))

            # ----------------------------------
            # DADOS PARA O GEMINI
            # ----------------------------------

            analysis_data = {

                'analysis_type': 'annual',

                'year': year,

                'start_date': start_date.strftime('%d/%m/%Y'),

                'end_date': end_date.strftime('%d/%m/%Y'),

                'hours_goal': float(hours_goal),

                'completed_hours': float(annual_hours),

                'remaining_hours': float(remaining_hours),

                'completion_percentage': float(
                    completion_percentage
                ),

                'days_remaining': days_remaining,

                'required_daily_hours': float(
                    required_daily_hours
                ),

                'annual_studies': annual_studies,

                'report_found': annual_report_found,

            }

            # ----------------------------------
            # INTEGRAÇÃO COM GEMINI
            # ----------------------------------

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

    # ----------------------------------
    # CONTEXTO DO TEMPLATE
    # ----------------------------------

    context = {

        'current_year': current_service_year,

        'selected_year': selected_year,

        'analysis_type': analysis_type,

        'hours_goal': hours_goal,

        'annual_hours': annual_hours,

        'annual_studies': annual_studies,

        'remaining_hours': remaining_hours,

        'completion_percentage': completion_percentage,

        'days_remaining': days_remaining,

        'required_daily_hours': required_daily_hours,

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
