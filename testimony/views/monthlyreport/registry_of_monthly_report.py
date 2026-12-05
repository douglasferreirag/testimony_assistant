
from datetime import date

from django.shortcuts import render, redirect
from django.contrib import messages

from testimony.models import MonthlyReport


def registry_of_monthly_report(request):

    # Recuperar mês e ano atuais
    today = date.today()

    current_month = today.month
    current_year = today.year

    if request.method == 'POST':

        month = request.POST.get('month')
        year = request.POST.get('year')
        participated = request.POST.get('participated')
        hours = request.POST.get('hours') or None
        studies = request.POST.get('studies') or None

        # Convert participation to boolean
        participated = participated == 'True'

        # Check if monthly report already exists
        if MonthlyReport.objects.filter(
            month=month,
            year=year
        ).exists():

            messages.warning(
                request,
                'Já existe um relatório cadastrado para este mês.',
                extra_tags='monthly_report'
            )

            return redirect('registry_of_monthly_report')

        # Create monthly report
        MonthlyReport.objects.create(
            month=month,
            year=year,
            participated=participated,
            hours=hours,
            studies=studies
        )

        messages.success(
            request,
            'Relatório mensal cadastrado com sucesso!',
            extra_tags='monthly_report'
        )

        return redirect('registry_of_monthly_report')

    return render(
        request,
        'testimony/monthly_report/registry/registry_of_monthly_report.html',
        {
            'current_month': current_month,
            'current_year': current_year
        }
    )
