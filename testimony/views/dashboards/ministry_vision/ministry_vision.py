import logging

from datetime import date

from django.shortcuts import render
from django.core.exceptions import ValidationError
from django.utils import timezone

from testimony.models.monthlyreport import MonthlyReport

from testimony.services.dashboards.ministry_vision.ministry_vision_service import (
    get_dashboard_data
)


logger = logging.getLogger(__name__)


# ==========================================================
# VIEW: VISÃO GERAL DO MINISTÉRIO
# ==========================================================

def ministry_vision(request):
    """
    View responsável por:

    - Consultar os registros no banco de dados.
    - Identificar o ano de serviço atual.
    - Receber o filtro de ano de serviço.
    - Validar o ano informado.
    - Definir o período de setembro a agosto.
    - Encaminhar os registros para o Service.
    - Disponibilizar os dados do filtro ao template.
    - Renderizar o dashboard.

    Não realiza cálculos de indicadores.
    Não prepara gráficos.
    Não formata dados para apresentação.
    """

    template_name = (
        "testimony/dashboards/ministry_vision/ministry_vision.html"
    )

    # ======================================================
    # CONSULTA AO BANCO DE DADOS
    # ======================================================

    reports = MonthlyReport.objects.all().order_by("date")

    # ======================================================
    # IDENTIFICAÇÃO DO ANO DE SERVIÇO ATUAL
    # ======================================================

    today = timezone.localdate()

    current_service_year = (
        today.year + 1
        if today.month >= 9
        else today.year
    )

    # Por padrão, exibe o ano de serviço atual.
    service_year = current_service_year

    # ======================================================
    # PARÂMETROS DO FILTRO
    # ======================================================

    service_year_param = request.GET.get(
        "service_year",
        ""
    ).strip()

    filter_error = None

    # ======================================================
    # VALIDAÇÃO DO ANO DE SERVIÇO
    # ======================================================

    try:

        if service_year_param:

            if not service_year_param.isdigit():
                raise ValidationError(
                    "Ano de serviço inválido."
                )

            selected_year = int(service_year_param)

            if not 1900 <= selected_year <= 9999:
                raise ValidationError(
                    "Ano de serviço inválido."
                )

            service_year = selected_year

    except ValidationError as error:

        logger.warning(
            "Filtro de ano de serviço inválido: %s",
            error
        )

        filter_error = str(error)

        # Em caso de erro, utiliza o ano atual.
        service_year = current_service_year

    # ======================================================
    # DEFINIÇÃO DO PERÍODO DO ANO DE SERVIÇO
    # ======================================================

    start_date = date(
        service_year - 1,
        9,
        1
    )

    end_date = date(
        service_year,
        8,
        31
    )

    # ======================================================
    # SERVICE
    # ======================================================

    try:

        context = get_dashboard_data(
            reports=reports,
            start_date=start_date,
            end_date=end_date
        )

        # ==================================================
        # DADOS DO ANO DE SERVIÇO PARA O TEMPLATE
        # ==================================================

        context.update({
            "service_year": service_year,
            "current_service_year": current_service_year,
            "filter_error": filter_error,
        })

        # ==================================================
        # RENDERIZAÇÃO
        # ==================================================

        return render(
            request,
            template_name,
            context
        )

    except Exception:

        logger.exception(
            "Erro ao carregar o dashboard de visão geral."
        )

        raise