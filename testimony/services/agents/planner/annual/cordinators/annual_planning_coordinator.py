import logging

from testimony.services.agents.planner.annual.annual_planning_analyst import (
    analyze_annual_planning
)

from testimony.services.agents.planner.annual.annual_planning_strategist import (
    generate_annual_strategy
)

from testimony.services.agents.planner.annual.annual_schedule_agent import (
    generate_annual_schedule
)

from testimony.services.agents.planner.annual.annual_planning_evaluator import (
    evaluate_annual_plan
)


logger = logging.getLogger(__name__)


def validate_monthly_distribution(analysis_data):

    """
    Valida a distribuição matemática das horas
    calculada pelo Django.

    A soma das metas mensais deve ser exatamente
    igual ao saldo restante da meta anual.
    """

    monthly_targets = analysis_data.get(
        "monthly_targets",
        []
    )

    remaining_minutes = analysis_data.get(
        "remaining_minutes",
        0
    )

    if not isinstance(monthly_targets, list):

        raise ValueError(
            "A distribuição mensal de horas possui formato inválido."
        )

    try:

        remaining_minutes = int(remaining_minutes)

    except (TypeError, ValueError):

        raise ValueError(
            "O saldo restante de horas possui formato inválido."
        )

    if remaining_minutes < 0:

        raise ValueError(
            "O saldo restante de horas não pode ser negativo."
        )

    if remaining_minutes > 0 and not monthly_targets:

        raise ValueError(
            "Não existem metas mensais para distribuir "
            "as horas restantes."
        )

    distributed_minutes = 0

    for index, item in enumerate(monthly_targets):

        if not isinstance(item, dict):

            raise ValueError(
                f"A meta do mês na posição {index} possui formato inválido."
            )

        if "planned_minutes" not in item:

            raise ValueError(
                f"A meta do mês na posição {index} "
                "não possui o campo planned_minutes."
            )

        try:

            planned_minutes = int(
                item["planned_minutes"]
            )

        except (TypeError, ValueError):

            raise ValueError(
                f"A quantidade de minutos do mês na posição "
                f"{index} é inválida."
            )

        if planned_minutes < 0:

            raise ValueError(
                f"A meta do mês na posição {index} "
                "não pode ser negativa."
            )

        distributed_minutes += planned_minutes

    difference = (
        remaining_minutes - distributed_minutes
    )

    logger.info(
        "Saldo restante: %s minutos.",
        remaining_minutes
    )

    logger.info(
        "Total distribuído: %s minutos.",
        distributed_minutes
    )

    logger.info(
        "Diferença da distribuição: %s minutos.",
        difference
    )

    logger.info(
        "Quantidade de meses: %s.",
        len(monthly_targets)
    )

    if distributed_minutes != remaining_minutes:

        raise ValueError(
            "A soma das metas mensais não corresponde "
            "ao saldo restante da meta anual. "
            f"Saldo: {remaining_minutes} minutos. "
            f"Distribuído: {distributed_minutes} minutos. "
            f"Diferença: {difference} minutos."
        )

    return monthly_targets


def coordinate_annual_planning(analysis_data):

    """
    Coordena os quatro agentes responsáveis
    pelo planejamento anual de horas.

    RESPONSABILIDADES:

    Django:
    - Calcula as horas realizadas.
    - Calcula as horas restantes.
    - Identifica os meses disponíveis.
    - Distribui as horas restantes entre os meses.
    - Define as metas mensais oficiais.

    Inteligência artificial:
    - Interpreta os dados.
    - Desenvolve estratégias.
    - Organiza sugestões de atividades.
    - Avalia a viabilidade do planejamento.

    Os agentes não devem recalcular, modificar
    ou substituir as metas mensais fornecidas
    pelo Django.
    """

    try:

        logger.info(
            "Iniciando coordenação do planejamento anual."
        )

        # ==========================================
        # VALIDAÇÃO DOS DADOS DE ENTRADA
        # ==========================================

        if not isinstance(analysis_data, dict):

            raise ValueError(
                "Os dados do planejamento anual são inválidos."
            )

        # ==========================================
        # VALIDAÇÃO DA DISTRIBUIÇÃO MATEMÁTICA
        # ==========================================

        monthly_targets = validate_monthly_distribution(
            analysis_data
        )

        remaining_minutes = int(
            analysis_data.get(
                "remaining_minutes",
                0
            )
        )

        logger.info(
            "Distribuição mensal validada: "
            "%s minutos distribuídos em %s meses.",
            remaining_minutes,
            len(monthly_targets)
        )

        # ==========================================
        # 1. ANALISTA ANUAL
        # ==========================================

        logger.info(
            "Executando agente analista anual."
        )

        analyst_result = analyze_annual_planning(
            analysis_data
        )

        if not analyst_result:

            raise ValueError(
                "O analista anual retornou um resultado vazio."
            )

        # ==========================================
        # 2. ESTRATEGISTA ANUAL
        # ==========================================

        logger.info(
            "Executando agente estrategista anual."
        )

        strategy_result = generate_annual_strategy(
            analysis_data,
            analyst_result
        )

        if not strategy_result:

            raise ValueError(
                "O estrategista anual retornou um resultado vazio."
            )

        # ==========================================
        # 3. DISTRIBUIDOR DE HORAS
        # ==========================================

        logger.info(
            "Executando agente distribuidor de horas."
        )

        schedule_result = generate_annual_schedule(
            analysis_data,
            analyst_result,
            strategy_result
        )

        if not schedule_result:

            raise ValueError(
                "O distribuidor anual retornou um resultado vazio."
            )

        # ==========================================
        # 4. AVALIADOR ANUAL
        # ==========================================

        logger.info(
            "Executando agente avaliador anual."
        )

        evaluator_result = evaluate_annual_plan(
            analysis_data,
            analyst_result,
            strategy_result,
            schedule_result
        )

        if not evaluator_result:

            raise ValueError(
                "O avaliador anual retornou um resultado vazio."
            )

        # ==========================================
        # RESULTADO CONSOLIDADO
        # ==========================================

        logger.info(
            "Planejamento anual concluído com sucesso."
        )

        return {

            "analyst": analyst_result,

            "strategy": strategy_result,

            "schedule": schedule_result,

            "evaluator": evaluator_result,

            # Distribuição oficial calculada pelo Django.
            "monthly_targets": monthly_targets

        }

    except Exception:

        logger.exception(
            "Erro durante a coordenação do planejamento anual."
        )

        raise