from django.shortcuts import render

from testimony.models import MonthlyReport


def list_of_monthly_reports(request):

    # Recuperar relatórios em ordem decrescente de data
    monthly_reports = MonthlyReport.objects.all().order_by('-date')

    return render(
        request,
        'testimony/monthly_report/list/list_of_monthly_reports.html',
        {
            'monthly_reports': monthly_reports
        }
    )