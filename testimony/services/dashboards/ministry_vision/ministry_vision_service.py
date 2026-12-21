
import logging

from datetime import date, datetime, timedelta

from testimony.services.dashboards.ministry_vision.ministry_vision_analytics import (
    get_dashboard_analytics
)

from testimony.services.dashboards.ministry_vision.ministry_vision_presenter import (
    present_dashboard
)


logger = logging.getLogger(__name__)


# ==========================================================
# NORMALIZAÇÃO DE DATAS
# ==========================================================

def normalize_date(value):
    """
    Converte valores datetime em date.

    Aceita:
        date
        datetime
        None

    Retorna:
        date ou None
    """

    if value is None:
        return None

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    raise ValueError(
        f"Data inválida: {value!r}"
    )


# ==========================================================
# PERÍODOS
# ==========================================================

def get_period_dates(
    start_date=None,
    end_date=None,
    today=None
):
    """
    Define o período utilizado pelo dashboard.

    Quando não existem datas informadas,
    utiliza o ano atual até a data de hoje.

    Aceita períodos personalizados.
    """

    if today is None:
        today = date.today()

    today = normalize_date(today)

    start_date = normalize_date(start_date)

    end_date = normalize_date(end_date)

    # ------------------------------------------------------
    # PERÍODO PERSONALIZADO
    # ------------------------------------------------------

    if start_date and end_date:

        if start_date > end_date:

            raise ValueError(
                "A data inicial não pode ser posterior à data final."
            )

        return {
            "start_date": start_date,
            "end_date": end_date,
            "label": "Período personalizado"
        }

    # ------------------------------------------------------
    # SOMENTE DATA INICIAL
    # ------------------------------------------------------

    if start_date:

        if start_date > today:

            raise ValueError(
                "A data inicial não pode estar no futuro."
            )

        return {
            "start_date": start_date,
            "end_date": today,
            "label": "Período personalizado"
        }

    # ------------------------------------------------------
    # SOMENTE DATA FINAL
    # ------------------------------------------------------

    if end_date:

        start_date = date(
            end_date.year,
            1,
            1
        )

        return {
            "start_date": start_date,
            "end_date": end_date,
            "label": "Período personalizado"
        }

    # ------------------------------------------------------
    # PERÍODO PADRÃO
    # ------------------------------------------------------

    return {
        "start_date": date(
            today.year,
            1,
            1
        ),
        "end_date": today,
        "label": f"Ano de {today.year}"
    }


# ==========================================================
# COMPARAÇÃO ENTRE PERÍODOS
# ==========================================================

def get_comparison_dates(
    start_date,
    end_date
):
    """
    Calcula o período anterior equivalente.

    A comparação utiliza a mesma quantidade de dias
    do período atual.

    Exemplo:

    Atual:
        01/01/2026 até 31/03/2026

    Anterior:
        03/10/2025 até 31/12/2025
    """

    start_date = normalize_date(start_date)

    end_date = normalize_date(end_date)

    if not start_date or not end_date:

        raise ValueError(
            "As datas inicial e final são obrigatórias."
        )

    if start_date > end_date:

        raise ValueError(
            "A data inicial não pode ser posterior à data final."
        )

    period_duration = (
        end_date - start_date
    )

    previous_end_date = (
        start_date - timedelta(days=1)
    )

    previous_start_date = (
        previous_end_date - period_duration
    )

    return {
        "start_date": previous_start_date,
        "end_date": previous_end_date
    }


# ==========================================================
# VALIDAÇÃO DOS RESULTADOS DO ANALYTICS
# ==========================================================

def validate_analytics_data(analytics_data):
    """
    Verifica se o Analytics retornou a estrutura esperada.

    Não realiza cálculos estatísticos.
    Apenas valida a estrutura dos resultados.
    """

    if not isinstance(analytics_data, dict):

        raise TypeError(
            "O Analytics precisa retornar um dicionário."
        )

    required_sections = (
        "dashboard",
        "evolution",
        "participation",
        "comparison",
    )

    for section in required_sections:

        if section not in analytics_data:

            raise KeyError(
                f"Seção ausente no resultado do Analytics: {section}"
            )

        if not isinstance(
            analytics_data[section],
            dict
        ):

            raise TypeError(
                f"A seção '{section}' precisa ser um dicionário."
            )

    return analytics_data


# ==========================================================
# COORDENAÇÃO DO DASHBOARD
# ==========================================================

def get_dashboard_data(
    reports,
    start_date=None,
    end_date=None
):
    """
    Coordena o processamento completo do dashboard.

    Responsabilidades:

    1. Receber os registros consultados pela View.
    2. Determinar o período de análise.
    3. Determinar o período anterior.
    4. Encaminhar os dados para o Analytics.
    5. Receber os resultados das análises.
    6. Validar a estrutura dos resultados.
    7. Encaminhar os resultados para o Presenter.
    8. Retornar o contexto final para a View.

    Não consulta diretamente o banco.
    Não realiza cálculos estatísticos.
    Não prepara gráficos diretamente.
    """

    try:

        # ==================================================
        # 1. VALIDAÇÃO DOS REGISTROS
        # ==================================================

        if reports is None:

            raise ValueError(
                "Os registros do dashboard não foram fornecidos."
            )

        # ==================================================
        # 2. DEFINIÇÃO DO PERÍODO ATUAL
        # ==================================================

        period = get_period_dates(
            start_date=start_date,
            end_date=end_date
        )

        current_start_date = period["start_date"]

        current_end_date = period["end_date"]

        # ==================================================
        # 3. DEFINIÇÃO DO PERÍODO ANTERIOR
        # ==================================================

        previous_period = get_comparison_dates(
            current_start_date,
            current_end_date
        )

        previous_start_date = previous_period["start_date"]

        previous_end_date = previous_period["end_date"]

        # ==================================================
        # 4. ANÁLISE DOS DADOS
        # ==================================================

        analytics_data = get_dashboard_analytics(

            reports=reports,

            start_date=current_start_date,

            end_date=current_end_date,

            previous_start_date=previous_start_date,

            previous_end_date=previous_end_date

        )

        # ==================================================
        # 5. VALIDAÇÃO DOS RESULTADOS
        # ==================================================

        analytics_data = validate_analytics_data(
            analytics_data
        )

        # ==================================================
        # 6. PREPARAÇÃO DA APRESENTAÇÃO
        # ==================================================

        presenter_data = {

            "dashboard": analytics_data["dashboard"],

            "evolution": analytics_data["evolution"],

            "participation": analytics_data["participation"],

            "comparison": analytics_data["comparison"],

            "period": period,

        }

        context = present_dashboard(
            presenter_data
        )

        # ==================================================
        # 7. INFORMAÇÕES COMPLEMENTARES
        # ==================================================

        context.update({

            "period": period,

            "selected_period": period,

            "start_date": current_start_date,

            "end_date": current_end_date,

            "previous_period": previous_period,

        })

        # ==================================================
        # 8. VALIDAÇÃO DO HISTÓRICO MENSAL
        # ==================================================

        monthly_history = context.get(
            "monthly_history",
            []
        )

        if not isinstance(monthly_history, list):

            raise TypeError(
                "O histórico mensal precisa ser uma lista."
            )

        # ==================================================
        # 9. LOG
        # ==================================================

        logger.info(
            "Dashboard processado com sucesso. "
            "Período: %s até %s | "
            "Registros recebidos: %s | "
            "Meses no histórico: %s.",
            current_start_date,
            current_end_date,
            reports.count() if hasattr(reports, "count") else "N/A",
            len(monthly_history)
        )

        # ==================================================
        # 10. RESULTADO FINAL
        # ==================================================

        return context

    except Exception:

        logger.exception(
            "Erro ao coordenar os dados do dashboard."
        )

        raise
