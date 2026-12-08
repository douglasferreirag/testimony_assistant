
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from django.shortcuts import render
from django.db.models import Sum, Count, Max
from django.utils import timezone

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.gemini_service import (
    generate_monthly_hours_analysis
)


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
    # DADOS DO PLANEJAMENTO
    # ==================================

    days_remaining = 0
    buffer_days = 0
    planning_days = 0

    required_daily_hours = Decimal('0.0')

    # ==================================
    # RESULTADO DA INTELIGÊNCIA ARTIFICIAL
    # ==================================

    ai_analysis = None
    ai_suggestions = None

    analysis_data = None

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

            if year < 1900 or year > today.year:
                raise ValueError

            if month < 1 or month > 12:
                raise ValueError

            if not hours_goal.is_finite() or hours_goal <= 0:
                raise ValueError

            if analysis_type != 'monthly':
                raise ValueError

            # Impede selecionar meses futuros
            if year == today.year and month > today.month:
                raise ValueError

        except (ValueError, TypeError, InvalidOperation):

            errors.append(
                'Informe corretamente o mês, o ano e a meta de horas.'
            )

        else:

            # ==================================
            # CONSULTA DOS REGISTROS MENSAIS
            # ==================================

            monthly_reports = MonthlyReport.objects.filter(
                month=month,
                year=year
            )

            # ==================================
            # CONSOLIDAÇÃO DOS REGISTROS
            # ==================================

            monthly_totals = monthly_reports.aggregate(

                total_hours=Sum('hours'),

                total_studies=Sum('studies'),

                total_reports=Count('id'),

                latest_record=Max('created_at')

            )

            # ==================================
            # IDENTIFICAÇÃO DOS REGISTROS
            # ==================================

            monthly_report_found = (
                monthly_totals['total_reports'] > 0
            )

            # Total de horas
            monthly_hours = (
                monthly_totals['total_hours']
                if monthly_totals['total_hours'] is not None
                else Decimal('0.0')
            )

            # Total de estudos
            monthly_studies = (
                monthly_totals['total_studies'] or 0
            )

            # Última data de registro
            latest_record = monthly_totals['latest_record']

            if latest_record:

                last_record_date = timezone.localtime(
                    latest_record
                ).date()

            # ==================================
            # COMPARAÇÃO COM A META
            # ==================================

            remaining_hours = max(
                hours_goal - monthly_hours,
                Decimal('0.0')
            )

            completion_percentage = (
                monthly_hours / hours_goal * 100
            ).quantize(Decimal('0.01'))

            # ==================================
            # IDENTIFICAÇÃO DO FIM DO MÊS
            # ==================================

            if month == 12:

                next_month = date(year + 1, 1, 1)

            else:

                next_month = date(year, month + 1, 1)

            month_end = next_month - timedelta(days=1)

            month_start = date(year, month, 1)

            # ==================================
            # CÁLCULO DOS DIAS DISPONÍVEIS
            # ==================================

            if year == today.year and month == today.month:

                # Utiliza a data do último registro.
                # Caso não existam registros, utiliza a data atual.

                reference_date = last_record_date or today

                # Garante que a referência esteja dentro do mês
                reference_date = max(
                    month_start,
                    min(reference_date, today)
                )

                # Considera o dia do último registro
                # como disponível para o planejamento.

                days_remaining = (
                    month_end - reference_date
                ).days + 1

            else:

                # Meses anteriores já encerrados
                days_remaining = 0

            # ==================================
            # RESERVA DE DIAS PARA FOLGA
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

            if remaining_hours > 0 and planning_days > 0:

                required_daily_hours = (
                    remaining_hours / planning_days
                ).quantize(Decimal('0.01'))

            # ==================================
            # DADOS PARA O GEMINI
            # ==================================

            analysis_data = {

                'analysis_type': 'monthly',

                'month': month,

                'year': year,

                'today': today.strftime('%d/%m/%Y'),

                'last_record_date': (
                    last_record_date.strftime('%d/%m/%Y')
                    if last_record_date
                    else None
                ),

                'hours_goal': float(hours_goal),

                'completed_hours': float(monthly_hours),

                'remaining_hours': float(remaining_hours),

                'completion_percentage': float(
                    completion_percentage
                ),

                'monthly_studies': monthly_studies,

                'report_found': monthly_report_found,

                'days_remaining': days_remaining,

                'buffer_days': buffer_days,

                'planning_days': planning_days,

                'required_daily_hours': float(
                    required_daily_hours
                ),

            }

            # ==================================
            # GERAÇÃO DA ESTRATÉGIA COM GEMINI
            # ==================================

            try:

                ai_result = generate_monthly_hours_analysis(
                    analysis_data
                )

                if not isinstance(ai_result, dict):

                    raise ValueError(
                        'Formato de resposta da IA inválido.'
                    )

                ai_analysis = ai_result.get(
                    'analysis',
                    ''
                )

                ai_suggestions = ai_result.get(
                    'suggestions',
                    ''
                )

                if not ai_analysis and not ai_suggestions:

                    raise ValueError(
                        'A inteligência artificial não retornou '
                        'uma estratégia válida.'
                    )

            except Exception as error:

                print(
                    f'Erro ao gerar estratégia mensal: {error}'
                )

                ai_analysis = (
                    'Não foi possível gerar a análise do planejamento '
                    'neste momento. Os dados do período foram '
                    'calculados normalmente. Tente novamente.'
                )

                ai_suggestions = (
                    'As estratégias de planejamento estarão disponíveis '
                    'quando o serviço de inteligência artificial '
                    'estiver funcionando novamente.'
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

        'buffer_days': buffer_days,

        'planning_days': planning_days,

        'required_daily_hours': required_daily_hours,

        'monthly_report_found': monthly_report_found,

        'last_record_date': last_record_date,

        'analysis_data': analysis_data,

        'ai_analysis': ai_analysis,

        'ai_suggestions': ai_suggestions,

        'errors': errors,

    }

    return render(
        request,
        'testimony/planner/monthly_hours/planner_of_monthly_hours.html',
        context
    )
