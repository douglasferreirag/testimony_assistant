from django.shortcuts import render

from testimony.models import MonthlyReport


def list_of_monthly_reports(request):

    monthly_reports = MonthlyReport.objects.all()

    return render(
        request,
        'testimony/monthly_report/list/list_of_monthly_reports.html',
        {
            'monthly_reports': monthly_reports
        }
    )