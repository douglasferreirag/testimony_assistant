
import logging

from datetime import date, datetime


logger = logging.getLogger(__name__)


# ==========================================================
# NORMALIZAÇÃO
# ==========================================================

def normalize_mapping(data):
    """
    Garante que o valor recebido seja um dicionário.
    """

    if isinstance(data, dict):
        return data

    return {}


def safe_number(value, default=0):
    """
    Converte valores numéricos com segurança.
    """

    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def safe_int(value, default=0):
    """
    Converte valores para inteiro com segurança.
    """

    try:
        if value is None:
            return default

        return int(float(value))

    except (TypeError, ValueError, OverflowError):
        return default


def normalize_boolean(value):
    """
    Normaliza valores booleanos.

    Evita que strings como 'False' sejam interpretadas
    incorretamente como True.
    """

    if isinstance(value, bool):
        return value

    if value is None:
        return False

    if isinstance(value, (int, float)):
        return value != 0

    if isinstance(value, str):
        normalized = value.strip().lower()

        return normalized in (
            "true",
            "1",
            "sim",
            "yes",
            "participou",
            "com participação",
        )

    return bool(value)


def normalize_list(value):
    """
    Garante que o valor recebido seja uma lista.
    """

    if isinstance(value, (list, tuple)):
        return list(value)

    return []


# ==========================================================
# FORMATAÇÃO
# ==========================================================

def format_minutes(minutes):
    """
    Formata minutos no padrão HH:MM.

    Suporta valores superiores a 24 horas.
    """

    try:
        minutes = max(0, int(minutes or 0))

    except (TypeError, ValueError, OverflowError):
        minutes = 0

    hours = minutes // 60
    remaining_minutes = minutes % 60

    return f"{hours:02d}:{remaining_minutes:02d}"


def hours_to_minutes(hours):
    """
    Converte horas decimais em minutos inteiros.

    Exemplo:
        1.5 -> 90 minutos
        2.25 -> 135 minutos

    Utilizado somente quando o Analytics não fornece
    diretamente o total de minutos.
    """

    try:
        hours = max(0, safe_number(hours))

        return round(hours * 60)

    except (TypeError, ValueError, OverflowError):
        return 0


def format_percentage(value, show_sign=True):
    """
    Formata percentuais.

    Exemplos:
        15.5  -> +15,50%
        -8.2  -> -8,20%
        0     -> 0,00%
        None  -> —
    """

    if value is None:
        return "—"

    try:
        value = float(value)

    except (TypeError, ValueError):
        return "—"

    formatted = f"{abs(value):.2f}".replace(".", ",")

    if value < 0:
        return f"-{formatted}%"

    if value > 0 and show_sign:
        return f"+{formatted}%"

    return f"{formatted}%"


# ==========================================================
# VARIAÇÕES
# ==========================================================

def get_variation_status(value):
    """
    Identifica a direção da variação.
    """

    if value is None:
        return "unavailable"

    try:
        value = float(value)

    except (TypeError, ValueError):
        return "unavailable"

    if value > 0:
        return "positive"

    if value < 0:
        return "negative"

    return "neutral"


def get_variation_icon(value):
    """
    Retorna um ícone de acordo com a variação.
    """

    status = get_variation_status(value)

    icons = {
        "positive": "bi bi-arrow-up-right",
        "negative": "bi bi-arrow-down-right",
        "neutral": "bi bi-dash",
        "unavailable": "bi bi-dash-circle",
    }

    return icons.get(status, "bi bi-dash-circle")


# ==========================================================
# INDICADORES DO DASHBOARD
# ==========================================================

def prepare_dashboard_indicators(
    dashboard,
    comparison=None
):
    """
    Prepara os indicadores gerais para o template.
    """

    dashboard = normalize_mapping(dashboard)
    comparison = normalize_mapping(comparison)

    hours_comparison = normalize_mapping(
        comparison.get("hours")
    )

    studies_comparison = normalize_mapping(
        comparison.get("studies")
    )

    participation_comparison = normalize_mapping(
        comparison.get("participation")
    )

    total_minutes = safe_int(
        dashboard.get("total_minutes", 0)
    )

    average_minutes = safe_int(
        dashboard.get("average_minutes", 0)
    )

    hours_change = hours_comparison.get("change")
    studies_change = studies_comparison.get("change")
    participation_change = participation_comparison.get("change")

    result = dict(dashboard)

    # ------------------------------------------------------
    # HORAS
    # ------------------------------------------------------

    result["total_hours"] = dashboard.get(
        "total_hours",
        0
    )

    result["total_minutes"] = total_minutes

    result["total_hours_formatted"] = format_minutes(
        total_minutes
    )

    result["average_hours"] = dashboard.get(
        "average_hours",
        0
    )

    result["average_minutes"] = average_minutes

    result["average_hours_formatted"] = format_minutes(
        average_minutes
    )

    # ------------------------------------------------------
    # ESTUDOS
    # ------------------------------------------------------

    result["total_studies"] = safe_int(
        dashboard.get("total_studies", 0)
    )

    # ------------------------------------------------------
    # PARTICIPAÇÃO
    # ------------------------------------------------------

    result["participation_rate"] = safe_number(
        dashboard.get("participation_rate")
    )

    result["participation_rate_formatted"] = format_percentage(
        result["participation_rate"],
        show_sign=False
    )

    # ------------------------------------------------------
    # REGISTROS E MESES
    # ------------------------------------------------------

    result["total_records"] = safe_int(
        dashboard.get("total_records", 0)
    )

    result["total_months"] = safe_int(
        dashboard.get("total_months", 0)
    )

    result["months_with_records"] = safe_int(
        dashboard.get("months_with_records", 0)
    )

    result["participation_months"] = safe_int(
        dashboard.get("participation_months", 0)
    )

    result["months_without_participation"] = safe_int(
        dashboard.get("months_without_participation", 0)
    )

    result["months_without_records"] = safe_int(
        dashboard.get("months_without_records", 0)
    )

    # ------------------------------------------------------
    # VARIAÇÃO DE HORAS
    # ------------------------------------------------------

    result["hours_change"] = hours_change

    result["hours_change_formatted"] = format_percentage(
        hours_change
    )

    result["hours_change_status"] = get_variation_status(
        hours_change
    )

    result["hours_change_icon"] = get_variation_icon(
        hours_change
    )

    # ------------------------------------------------------
    # VARIAÇÃO DE ESTUDOS
    # ------------------------------------------------------

    result["studies_change"] = studies_change

    result["studies_change_formatted"] = format_percentage(
        studies_change
    )

    result["studies_change_status"] = get_variation_status(
        studies_change
    )

    result["studies_change_icon"] = get_variation_icon(
        studies_change
    )

    # ------------------------------------------------------
    # VARIAÇÃO DE PARTICIPAÇÃO
    # ------------------------------------------------------

    result["participation_change"] = participation_change

    result["participation_change_formatted"] = format_percentage(
        participation_change
    )

    result["participation_change_status"] = get_variation_status(
        participation_change
    )

    result["participation_change_icon"] = get_variation_icon(
        participation_change
    )

    return result


# ==========================================================
# EVOLUÇÃO E GRÁFICOS
# ==========================================================

def prepare_evolution_charts(evolution):
    """
    Prepara os dados para os gráficos Chart.js.

    Mantém os dados originais e disponibiliza também
    os campos utilizados diretamente pelo template.

    Gera um histórico mensal JSON-serializável.
    """

    evolution = normalize_mapping(evolution)

    # ------------------------------------------------------
    # DADOS ORIGINAIS
    # ------------------------------------------------------

    labels = normalize_list(
        evolution.get("labels")
    )

    hours = normalize_list(
        evolution.get("hours")
    )

    hours_minutes = normalize_list(
        evolution.get("hours_minutes")
    )

    formatted_hours = normalize_list(
        evolution.get("formatted_hours")
    )

    studies = normalize_list(
        evolution.get("studies")
    )

    participation = normalize_list(
        evolution.get("participation")
    )

    # ------------------------------------------------------
    # TAMANHO DO HISTÓRICO
    # ------------------------------------------------------

    size = len(labels)

    # ------------------------------------------------------
    # NORMALIZAÇÃO DAS HORAS
    # ------------------------------------------------------

    hours = [
        safe_number(value)
        for value in hours
    ]

    # ------------------------------------------------------
    # NORMALIZAÇÃO DOS ESTUDOS
    # ------------------------------------------------------

    studies = [
        safe_int(value)
        for value in studies
    ]

    # ------------------------------------------------------
    # NORMALIZAÇÃO DA PARTICIPAÇÃO
    # ------------------------------------------------------

    participation = [
        normalize_boolean(value)
        for value in participation
    ]

    # ------------------------------------------------------
    # GARANTIA DE CONSISTÊNCIA
    # ------------------------------------------------------

    hours = (hours + [0] * size)[:size]

    studies = (studies + [0] * size)[:size]

    participation = (
        participation + [False] * size
    )[:size]

    # ------------------------------------------------------
    # NORMALIZAÇÃO DOS MINUTOS
    # ------------------------------------------------------

    normalized_minutes = []

    for index in range(size):

        if index < len(hours_minutes):

            minutes = safe_int(
                hours_minutes[index]
            )

        else:

            minutes = hours_to_minutes(
                hours[index]
            )

        # Evita valores negativos.
        minutes = max(0, minutes)

        normalized_minutes.append(minutes)

    hours_minutes = normalized_minutes

    # ------------------------------------------------------
    # FORMATAÇÃO DAS HORAS
    # ------------------------------------------------------

    formatted_hours = [
        format_minutes(minutes)
        for minutes in hours_minutes
    ]

    # ------------------------------------------------------
    # HISTÓRICO MENSAL
    # ------------------------------------------------------

    monthly_history = []

    for index, label in enumerate(labels):

        minutes = hours_minutes[index]

        monthly_history.append({

            "month": str(label),

            "hours": hours[index],

            "hours_minutes": minutes,

            "formatted_hours": format_minutes(
                minutes
            ),

            "studies": studies[index],

            "participation": participation[index],

            "participation_label": (
                "Com participação"
                if participation[index]
                else "Sem participação"
            ),

        })

    # ------------------------------------------------------
    # RESULTADO
    # ------------------------------------------------------

    result = dict(evolution)

    result.update({

        "labels": labels,

        "hours": hours,

        "hours_minutes": hours_minutes,

        "formatted_hours": formatted_hours,

        "studies": studies,

        "participation": participation,

        # Campos utilizados diretamente pelos gráficos.
        "chart_labels": labels,

        "chart_values": hours,

        "chart_studies": studies,

        "chart_participation": participation,

        "chart_hours_formatted": formatted_hours,

        # Histórico utilizado pelo template.
        "monthly_history": monthly_history,

    })

    return result


# ==========================================================
# PARTICIPAÇÃO
# ==========================================================

def prepare_participation(participation):
    """
    Prepara os dados estatísticos de participação.
    """

    participation = normalize_mapping(participation)

    participated = safe_int(
        participation.get("participated", 0)
    )

    not_participated = safe_int(
        participation.get("not_participated", 0)
    )

    without_records = safe_int(
        participation.get("without_records", 0)
    )

    total = safe_int(
        participation.get("total", 0)
    )

    months_with_records = safe_int(
        participation.get("months_with_records", 0)
    )

    rate = safe_number(
        participation.get("rate")
    )

    result = dict(participation)

    result.update({

        "participated": participated,

        "not_participated": not_participated,

        "without_records": without_records,

        "total": total,

        "months_with_records": months_with_records,

        "rate": rate,

        "rate_formatted": format_percentage(
            rate,
            show_sign=False
        ),

        "chart_labels": [
            "Com participação",
            "Sem participação",
            "Sem registros",
        ],

        "chart_values": [
            participated,
            not_participated,
            without_records,
        ],

    })

    return result


# ==========================================================
# COMPARAÇÃO
# ==========================================================

def get_empty_comparison():
    """
    Estrutura padrão quando não existem dados comparativos.
    """

    return {

        "current": {},

        "previous": {},

        "hours": {
            "current": "00:00",
            "previous": "00:00",
            "change": None,
        },

        "studies": {
            "current": 0,
            "previous": 0,
            "change": None,
        },

        "participation": {
            "current": 0,
            "previous": 0,
            "change": None,
        },

    }


def prepare_comparison(comparison):
    """
    Prepara os dados da comparação entre períodos.
    """

    comparison = normalize_mapping(comparison)

    if not comparison:
        comparison = get_empty_comparison()

    hours = normalize_mapping(
        comparison.get("hours")
    )

    studies = normalize_mapping(
        comparison.get("studies")
    )

    participation = normalize_mapping(
        comparison.get("participation")
    )

    # ------------------------------------------------------
    # HORAS
    # ------------------------------------------------------

    hours_change = hours.get("change")

    # ------------------------------------------------------
    # ESTUDOS
    # ------------------------------------------------------

    studies_change = studies.get("change")

    # ------------------------------------------------------
    # PARTICIPAÇÃO
    # ------------------------------------------------------

    participation_change = participation.get("change")

    result = dict(comparison)

    result["hours"] = {

        **hours,

        "change": hours_change,

        "change_formatted": format_percentage(
            hours_change
        ),

        "change_status": get_variation_status(
            hours_change
        ),

        "change_icon": get_variation_icon(
            hours_change
        ),

    }

    result["studies"] = {

        **studies,

        "change": studies_change,

        "change_formatted": format_percentage(
            studies_change
        ),

        "change_status": get_variation_status(
            studies_change
        ),

        "change_icon": get_variation_icon(
            studies_change
        ),

    }

    result["participation"] = {

        **participation,

        "change": participation_change,

        "change_formatted": format_percentage(
            participation_change
        ),

        "change_status": get_variation_status(
            participation_change
        ),

        "change_icon": get_variation_icon(
            participation_change
        ),

    }

    return result


# ==========================================================
# PERÍODO
# ==========================================================

def prepare_period(period):
    """
    Prepara as informações do período selecionado.
    """

    period = normalize_mapping(period)

    start_date = period.get("start_date")

    end_date = period.get("end_date")

    previous_start = period.get("previous_start")

    previous_end = period.get("previous_end")

    name = (
        period.get("name")
        or period.get("label")
        or "Período selecionado"
    )

    result = dict(period)

    result.update({

        "name": name,

        "label": name,

        "start_date": start_date,

        "end_date": end_date,

        "previous_start": previous_start,

        "previous_end": previous_end,

    })

    return result


# ==========================================================
# ESTADO DO DASHBOARD
# ==========================================================

def prepare_dashboard_state(
    dashboard,
    evolution
):
    """
    Identifica a situação dos dados apresentados.

    Estados:
        empty: nenhum registro.
        available: existem registros.
    """

    dashboard = normalize_mapping(dashboard)

    evolution = normalize_mapping(evolution)

    total_records = safe_int(
        dashboard.get("total_records", 0)
    )

    total_months = safe_int(
        dashboard.get("total_months", 0)
    )

    has_data = total_records > 0

    return {

        "has_data": has_data,

        "is_empty": not has_data,

        "status": (
            "available"
            if has_data
            else "empty"
        ),

        "total_records": total_records,

        "total_months": total_months,

        "message": (
            "Dados disponíveis para análise."
            if has_data
            else "Não existem registros para o período selecionado."
        ),

    }


# ==========================================================
# PRESENTER PRINCIPAL
# ==========================================================

def present_dashboard(data):
    """
    Organiza os resultados do Analytics para o template.

    Responsabilidades:
        1. Receber os resultados do Analytics.
        2. Preparar os indicadores.
        3. Preparar os gráficos.
        4. Preparar as estatísticas de participação.
        5. Preparar a comparação entre períodos.
        6. Preparar o período selecionado.
        7. Montar o contexto final do Django.
    """

    try:

        data = normalize_mapping(data)

        # ==================================================
        # DADOS RECEBIDOS DO ANALYTICS
        # ==================================================

        dashboard_data = normalize_mapping(
            data.get("dashboard")
        )

        evolution_data = normalize_mapping(
            data.get("evolution")
        )

        participation_data = normalize_mapping(
            data.get("participation")
        )

        comparison_data = normalize_mapping(
            data.get("comparison")
        )

        period_data = normalize_mapping(
            data.get("period")
        )

        # ==================================================
        # PREPARAÇÃO
        # ==================================================

        evolution = prepare_evolution_charts(
            evolution_data
        )

        dashboard = prepare_dashboard_indicators(
            dashboard_data,
            comparison_data
        )

        participation = prepare_participation(
            participation_data
        )

        comparison = prepare_comparison(
            comparison_data
        )

        period = prepare_period(
            period_data
        )

        state = prepare_dashboard_state(
            dashboard,
            evolution
        )

        # ==================================================
        # HISTÓRICO MENSAL
        # ==================================================

        monthly_history = evolution.get(
            "monthly_history",
            []
        )

        # ==================================================
        # CONTEXTO FINAL
        # ==================================================

        context = {

            "dashboard": dashboard,

            "evolution": evolution,

            "participation": participation,

            "comparison": comparison,

            "period": period,

            "selected_period": period,

            "state": state,

            "monthly_history": monthly_history,

        }

        # ==================================================
        # LOG
        # ==================================================

        logger.info(
            "Presenter do dashboard concluído. "
            "Registros: %s | Meses: %s | Histórico mensal: %s | Estado: %s",
            dashboard.get("total_records", 0),
            dashboard.get("total_months", 0),
            len(monthly_history),
            state.get("status")
        )

        return context

    except Exception:

        logger.exception(
            "Erro ao preparar o contexto do dashboard."
        )

        raise
