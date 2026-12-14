from datetime import date, timedelta

from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone

from testimony.models import MonthlyReport


def registry_of_monthly_report(request):

    # ==================================
    # DATA ATUAL
    # ==================================

    today = timezone.localdate()

    if request.method == 'POST':

        # ==================================
        # RECUPERAR DADOS DO FORMULÁRIO
        # ==================================

        report_date_input = request.POST.get('date') or today.isoformat()

        participated_input = request.POST.get('participated')

        hours_input = request.POST.get('hours', '').strip()

        studies_input = request.POST.get('studies', '').strip()

        try:

            # ==================================
            # CONVERTER DATA
            # ==================================

            report_date = date.fromisoformat(report_date_input)

            # ==================================
            # VALIDAR PARTICIPAÇÃO
            # ==================================

            if participated_input not in ['True', 'False']:
                raise ValueError('Participação inválida.')

            participated = participated_input == 'True'

            # ==================================
            # CONVERTER HORAS TRABALHADAS
            # ==================================

            hours_worked = None

            if hours_input:

                try:

                    hours_part, minutes_part = hours_input.split(':')

                    hours_part = int(hours_part)
                    minutes_part = int(minutes_part)

                except (ValueError, AttributeError):
                    raise ValueError('Formato de horas inválido.')

                if not (0 <= hours_part <= 23):
                    raise ValueError('Quantidade de horas inválida.')

                if not (0 <= minutes_part <= 59):
                    raise ValueError('Quantidade de minutos inválida.')

                hours_worked = timedelta(
                    hours=hours_part,
                    minutes=minutes_part
                )

            # ==================================
            # CONVERTER ESTUDOS
            # ==================================

            studies = None

            if studies_input:

                studies = int(studies_input)

                if studies < 0:
                    raise ValueError('Quantidade de estudos inválida.')

            # ==================================
            # CADASTRAR RELATÓRIO
            # ==================================

            MonthlyReport.objects.create(

                date=report_date,

                participated=participated,

                hours_worked=hours_worked,

                studies=studies

            )

            # ==================================
            # MENSAGEM DE SUCESSO
            # ==================================

            messages.success(
                request,
                'Relatório mensal cadastrado com sucesso!',
                extra_tags='monthly_report'
            )

            return redirect('registry_of_monthly_report')

        except (ValueError, TypeError, OverflowError) as error:

            print('ERRO NO CADASTRO:', repr(error))

            messages.error(
                request,
                'Verifique os dados informados e tente novamente.',
                extra_tags='monthly_report'
            )

    # ==================================
    # RENDERIZAR TEMPLATE
    # ==================================

    return render(
        request,
        'testimony/monthly_report/registry/registry_of_monthly_report.html',
        {
            'current_date': today
        }
    )