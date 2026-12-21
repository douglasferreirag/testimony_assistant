
import logging

from collections import defaultdict
from datetime import date, datetime


logger = logging.getLogger(__name__)


# ==========================================================
# CONVERSÕES E FORMATAÇÕES
# ==========================================================

def normalize_date(value):
    """
    Normaliza valores de data.

    Aceita date e datetime.
    """

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    return None


def duration_to_minutes(duration):
    """
    Converte DurationField em minutos inteiros.

    Suporta durações superiores a 24 horas.
    """

    if not duration:
        return 0

    try:

        minutes = int(
            duration.total_seconds() // 60
        )

        return max(0, minutes)

    except (AttributeError, TypeError, ValueError, OverflowError):

        logger.warning(
            "Não foi possível converter a duração: %s",
            duration
        )

        return 0


def format_minutes(minutes):
    """
    Formata minutos no padrão HH:MM.

    Exemplos:
        90    -> 01:30
        600   -> 10:00
        1530  -> 25:30
        3660  -> 61:00
    """

    try:

        minutes = max(
            0,
            int(minutes or 0)
        )

    except (TypeError, ValueError, OverflowError):

        minutes = 0

    hours = minutes // 60

    remaining_minutes = minutes % 60

    return f"{hours:02d}:{remaining_minutes:02d}"


# ==========================================================
# CÁLCULOS PERCENTUAIS
# ==========================================================

def calculate_percentage_change(previous, current):
    """
    Calcula a variação percentual entre dois valores.

    Retorna None quando não existe valor anterior
    para realizar a comparação.
    """

    previous = previous or 0

    current = current or 0

    if previous == 0:

        if current == 0:
            return 0

        return None

    return round(
        ((current - previous) / previous) * 100,
        2
    )


# ==========================================================
# PERÍODO E MESES
# ==========================================================

def get_month_range(
    start_date,
    end_date
):
    """
    Retorna todos os meses entre as datas informadas.

    Os meses são representados pelo primeiro dia de cada mês.
    """

    start_date = normalize_date(start_date)

    end_date = normalize_date(end_date)

    if not start_date or not end_date:
        return []

    if start_date > end_date:
        return []

    months = []

    current = date(
        start_date.year,
        start_date.month,
        1
    )

    last_month = date(
        end_date.year,
        end_date.month,
        1
    )

    while current <= last_month:

        months.append(current)

        if current.month == 12:

            current = date(
                current.year + 1,
                1,
                1
            )

        else:

            current = date(
                current.year,
                current.month + 1,
                1
            )

    return months


def format_month_label(month_date):
    """
    Retorna o nome do mês para apresentação nos gráficos.
    """

    months = [
        "Janeiro",
        "Fevereiro",
        "Março",
        "Abril",
        "Maio",
        "Junho",
        "Julho",
        "Agosto",
        "Setembro",
        "Outubro",
        "Novembro",
        "Dezembro",
    ]

    return (
        f"{months[month_date.month - 1]}/"
        f"{month_date.year}"
    )


# ==========================================================
# PREPARAÇÃO DOS REGISTROS
# ==========================================================

def filter_reports(
    reports,
    start_date=None,
    end_date=None
):
    """
    Filtra os registros recebidos pela View.

    Não realiza consultas ao banco de dados.
    """

    start_date = normalize_date(start_date)

    end_date = normalize_date(end_date)

    filtered = []

    for report in reports:

        report_date = normalize_date(
            report.date
        )

        if report_date is None:

            logger.warning(
                "Registro ignorado porque possui data inválida."
            )

            continue

        if start_date and report_date < start_date:
            continue

        if end_date and report_date > end_date:
            continue

        filtered.append(report)

    return filtered


def get_monthly_queryset(reports):
    """
    Extrai os campos necessários dos registros.

    Retorna uma estrutura simples para processamento
    em memória, sem novas consultas ao banco.

    Estrutura:
        (
            data,
            minutos,
            estudos,
            participação
        )
    """

    monthly_records = []

    for report in reports:

        report_date = normalize_date(
            report.date
        )

        if report_date is None:
            continue

        minutes = duration_to_minutes(
            report.hours_worked
        )

        try:

            studies = max(
                0,
                int(report.studies or 0)
            )

        except (TypeError, ValueError, OverflowError):

            studies = 0

        participated = bool(
            report.participated
        )

        monthly_records.append({

            "date": report_date,

            "minutes": minutes,

            "studies": studies,

            "participated": participated,

        })

    return monthly_records


# ==========================================================
# AGRUPAMENTO MENSAL
# ==========================================================

def get_monthly_data(
    reports,
    start_date=None,
    end_date=None
):
    """
    Agrupa os registros por mês.

    Meses sem registros também são incluídos quando
    existe um intervalo de datas definido.

    Cada mês possui:

        minutes:
            Total de minutos trabalhados.

        studies:
            Total de estudos bíblicos.

        records:
            Quantidade de registros.

        participated:
            Indica se houve participação no mês.

        not_participated:
            Indica se existe registro sem participação.
    """

    monthly_data = defaultdict(
        lambda: {

            "minutes": 0,

            "studies": 0,

            "records": 0,

            "participated": False,

            "not_participated": False,

        }
    )

    # ------------------------------------------------------
    # AGRUPAMENTO DOS REGISTROS
    # ------------------------------------------------------

    for report in reports:

        report_date = report["date"]

        minutes = report["minutes"]

        studies = report["studies"]

        participated = report["participated"]

        month_key = date(
            report_date.year,
            report_date.month,
            1
        )

        monthly_data[month_key]["minutes"] += minutes

        monthly_data[month_key]["studies"] += studies

        monthly_data[month_key]["records"] += 1

        if participated:

            monthly_data[month_key]["participated"] = True

        else:

            monthly_data[month_key]["not_participated"] = True

    # ------------------------------------------------------
    # INCLUSÃO DOS MESES SEM REGISTROS
    # ------------------------------------------------------

    if start_date and end_date:

        for month in get_month_range(
            start_date,
            end_date
        ):

            # defaultdict cria automaticamente
            # os valores zerados.
            monthly_data[month]

    # ------------------------------------------------------
    # ORDENAÇÃO CRONOLÓGICA
    # ------------------------------------------------------

    return dict(
        sorted(monthly_data.items())
    )


# ==========================================================
# INDICADORES GERAIS
# ==========================================================

def get_general_indicators(
    monthly_data,
    total_records=None
):
    """
    Calcula os indicadores gerais do período.

    A média de horas considera somente os meses
    que possuem registros.
    """

    # ------------------------------------------------------
    # TOTAL DE HORAS
    # ------------------------------------------------------

    total_minutes = sum(
        data["minutes"]
        for data in monthly_data.values()
    )

    # ------------------------------------------------------
    # TOTAL DE ESTUDOS
    # ------------------------------------------------------

    total_studies = sum(
        data["studies"]
        for data in monthly_data.values()
    )

    # ------------------------------------------------------
    # QUANTIDADE DE MESES
    # ------------------------------------------------------

    total_months = len(monthly_data)

    months_with_records = sum(
        1
        for data in monthly_data.values()
        if data["records"] > 0
    )

    # ------------------------------------------------------
    # PARTICIPAÇÃO
    # ------------------------------------------------------

    participation_months = sum(
        1
        for data in monthly_data.values()
        if data["participated"]
    )

    months_without_records = sum(
        1
        for data in monthly_data.values()
        if data["records"] == 0
    )

    months_without_participation = sum(
        1
        for data in monthly_data.values()
        if (
            data["records"] > 0
            and not data["participated"]
        )
    )

    # ------------------------------------------------------
    # TAXA DE PARTICIPAÇÃO
    # ------------------------------------------------------

    participation_rate = 0

    if months_with_records > 0:

        participation_rate = round(
            (
                participation_months
                / months_with_records
            ) * 100,
            2
        )

    # ------------------------------------------------------
    # MÉDIA DE HORAS
    # ------------------------------------------------------

    average_minutes = 0

    if months_with_records > 0:

        average_minutes = round(
            total_minutes / months_with_records
        )

    # ------------------------------------------------------
    # TOTAL DE REGISTROS
    # ------------------------------------------------------

    calculated_records = sum(
        data["records"]
        for data in monthly_data.values()
    )

    if total_records is None:

        total_records = calculated_records

    else:

        total_records = max(
            0,
            int(total_records)
        )

    # ------------------------------------------------------
    # RESULTADO
    # ------------------------------------------------------

    return {

        "total_hours": round(
            total_minutes / 60,
            2
        ),

        "total_minutes": total_minutes,

        "total_hours_formatted": format_minutes(
            total_minutes
        ),

        "total_studies": total_studies,

        "average_hours": round(
            average_minutes / 60,
            2
        ),

        "average_minutes": average_minutes,

        "average_hours_formatted": format_minutes(
            average_minutes
        ),

        "total_months": total_months,

        "months_with_records": months_with_records,

        "participation_months": participation_months,

        "months_without_participation": (
            months_without_participation
        ),

        "months_without_records": months_without_records,

        "participation_rate": participation_rate,

        "total_records": total_records,

    }


# ==========================================================
# EVOLUÇÃO MENSAL
# ==========================================================

def get_monthly_evolution(monthly_data):
    """
    Prepara os dados da evolução mensal.

    Os valores de hours são decimais para utilização
    em gráficos Chart.js.

    hours_minutes mantém o valor inteiro em minutos.

    formatted_hours mantém a representação HH:MM.
    """

    labels = []

    hours = []

    hours_minutes = []

    formatted_hours = []

    studies = []

    participation = []

    for month, data in monthly_data.items():

        minutes = data["minutes"]

        # --------------------------------------------------
        # RÓTULO DO MÊS
        # --------------------------------------------------

        labels.append(
            format_month_label(month)
        )

        # --------------------------------------------------
        # HORAS DECIMAIS
        # --------------------------------------------------

        hours.append(
            round(minutes / 60, 2)
        )

        # --------------------------------------------------
        # MINUTOS INTEIROS
        # --------------------------------------------------

        hours_minutes.append(
            minutes
        )

        # --------------------------------------------------
        # HORAS FORMATADAS
        # --------------------------------------------------

        formatted_hours.append(
            format_minutes(minutes)
        )

        # --------------------------------------------------
        # ESTUDOS
        # --------------------------------------------------

        studies.append(
            data["studies"]
        )

        # --------------------------------------------------
        # PARTICIPAÇÃO
        # --------------------------------------------------

        participation.append(
            data["participated"]
        )

    return {

        "labels": labels,

        "hours": hours,

        "hours_minutes": hours_minutes,

        "formatted_hours": formatted_hours,

        "studies": studies,

        "participation": participation,

    }


# ==========================================================
# ESTATÍSTICAS DE PARTICIPAÇÃO
# ==========================================================

def get_participation_statistics(monthly_data):
    """
    Calcula a distribuição da participação mensal.

    Categorias:

        participated:
            Meses com participação.

        not_participated:
            Meses com registros, mas sem participação.

        without_records:
            Meses sem registros.
    """

    participated = 0

    not_participated = 0

    without_records = 0

    months_with_records = 0

    # ------------------------------------------------------
    # CONTAGEM DOS MESES
    # ------------------------------------------------------

    for data in monthly_data.values():

        if data["records"] == 0:

            without_records += 1

        else:

            months_with_records += 1

            if data["participated"]:

                participated += 1

            else:

                not_participated += 1

    # ------------------------------------------------------
    # TOTAL DE MESES
    # ------------------------------------------------------

    total = len(monthly_data)

    # ------------------------------------------------------
    # TAXA DE PARTICIPAÇÃO
    # ------------------------------------------------------

    participation_rate = 0

    if months_with_records > 0:

        participation_rate = round(
            (
                participated
                / months_with_records
            ) * 100,
            2
        )

    # ------------------------------------------------------
    # RESULTADO
    # ------------------------------------------------------

    return {

        "participated": participated,

        "not_participated": not_participated,

        "without_records": without_records,

        "total": total,

        "months_with_records": months_with_records,

        "rate": participation_rate,

    }


# ==========================================================
# COMPARAÇÃO ENTRE PERÍODOS
# ==========================================================

def get_period_comparison(
    current_dashboard,
    previous_dashboard
):
    """
    Compara os indicadores do período atual
    com os indicadores do período anterior.
    """

    # ------------------------------------------------------
    # HORAS
    # ------------------------------------------------------

    current_minutes = current_dashboard[
        "total_minutes"
    ]

    previous_minutes = previous_dashboard[
        "total_minutes"
    ]

    # ------------------------------------------------------
    # ESTUDOS
    # ------------------------------------------------------

    current_studies = current_dashboard[
        "total_studies"
    ]

    previous_studies = previous_dashboard[
        "total_studies"
    ]

    # ------------------------------------------------------
    # PARTICIPAÇÃO
    # ------------------------------------------------------

    current_participation = current_dashboard[
        "participation_rate"
    ]

    previous_participation = previous_dashboard[
        "participation_rate"
    ]

    participation_change = round(
        current_participation - previous_participation,
        2
    )

    # ------------------------------------------------------
    # RESULTADO
    # ------------------------------------------------------

    return {

        "current": current_dashboard,

        "previous": previous_dashboard,

        "hours": {

            "current": format_minutes(
                current_minutes
            ),

            "previous": format_minutes(
                previous_minutes
            ),

            "change": calculate_percentage_change(
                previous_minutes,
                current_minutes
            ),

        },

        "studies": {

            "current": current_studies,

            "previous": previous_studies,

            "change": calculate_percentage_change(
                previous_studies,
                current_studies
            ),

        },

        "participation": {

            "current": current_participation,

            "previous": previous_participation,

            # Diferença em pontos percentuais.
            "change": participation_change,

        },

    }


# ==========================================================
# ANALYTICS PRINCIPAL
# ==========================================================

def get_dashboard_analytics(
    reports,
    start_date=None,
    end_date=None,
    previous_start_date=None,
    previous_end_date=None
):
    """
    Executa toda a análise do dashboard.

    Recebe os registros MonthlyReport já consultados
    pela View.

    Responsabilidades:

        1. Materializar os registros.
        2. Filtrar o período atual.
        3. Agrupar os dados por mês.
        4. Calcular indicadores gerais.
        5. Preparar evolução mensal.
        6. Calcular estatísticas de participação.
        7. Processar o período anterior.
        8. Comparar os períodos.

    Não realiza consultas ao banco de dados.
    """

    try:

        # ==================================================
        # 1. VALIDAÇÃO DOS REGISTROS
        # ==================================================

        if reports is None:

            reports = []

        start_date = normalize_date(
            start_date
        )

        end_date = normalize_date(
            end_date
        )

        previous_start_date = normalize_date(
            previous_start_date
        )

        previous_end_date = normalize_date(
            previous_end_date
        )

        # ==================================================
        # 2. MATERIALIZAÇÃO DOS REGISTROS
        # ==================================================

        all_reports = list(reports)

        logger.debug(
            "Analytics recebeu %s registros.",
            len(all_reports)
        )

        # ==================================================
        # 3. PERÍODO ATUAL
        # ==================================================

        current_reports = filter_reports(
            all_reports,
            start_date,
            end_date
        )

        current_monthly_queryset = get_monthly_queryset(
            current_reports
        )

        current_monthly_data = get_monthly_data(
            current_monthly_queryset,
            start_date,
            end_date
        )

        # ==================================================
        # 4. INDICADORES DO PERÍODO ATUAL
        # ==================================================

        current_dashboard = get_general_indicators(
            current_monthly_data,
            len(current_reports)
        )

        # ==================================================
        # 5. EVOLUÇÃO MENSAL
        # ==================================================

        current_evolution = get_monthly_evolution(
            current_monthly_data
        )

        # ==================================================
        # 6. PARTICIPAÇÃO
        # ==================================================

        current_participation = get_participation_statistics(
            current_monthly_data
        )

        # ==================================================
        # 7. PERÍODO ANTERIOR
        # ==================================================

        previous_reports = filter_reports(
            all_reports,
            previous_start_date,
            previous_end_date
        )

        previous_monthly_queryset = get_monthly_queryset(
            previous_reports
        )

        previous_monthly_data = get_monthly_data(
            previous_monthly_queryset,
            previous_start_date,
            previous_end_date
        )

        # ==================================================
        # 8. INDICADORES DO PERÍODO ANTERIOR
        # ==================================================

        previous_dashboard = get_general_indicators(
            previous_monthly_data,
            len(previous_reports)
        )

        # ==================================================
        # 9. COMPARAÇÃO ENTRE PERÍODOS
        # ==================================================

        comparison = get_period_comparison(
            current_dashboard,
            previous_dashboard
        )

        # ==================================================
        # 10. RESULTADO FINAL
        # ==================================================

        result = {

            "dashboard": current_dashboard,

            "evolution": current_evolution,

            "participation": current_participation,

            "comparison": comparison,

        }

        # ==================================================
        # 11. LOG
        # ==================================================

        logger.info(
            "Analytics do dashboard concluído. "
            "Registros atuais: %s | "
            "Registros anteriores: %s | "
            "Meses atuais: %s | "
            "Horas atuais: %s | "
            "Estudos atuais: %s",
            len(current_reports),
            len(previous_reports),
            current_dashboard["total_months"],
            current_dashboard["total_hours_formatted"],
            current_dashboard["total_studies"]
        )

        return result

    except Exception:

        logger.exception(
            "Erro ao executar Analytics do dashboard."
        )

        raise
