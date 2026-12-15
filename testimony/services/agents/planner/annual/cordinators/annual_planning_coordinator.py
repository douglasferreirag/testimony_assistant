import logging
import uuid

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


# ==================================================
# STATUS PERMITIDOS
# ==================================================

VALID_AGENT_STATUSES = {
    "SUCCESS",
    "ATTENTION",
    "FAVORABLE"
}


# ==================================================
# VALIDAÇÃO DE VALORES INTEIROS
# ==================================================

def validate_integer(value, field_name):

    """
    Valida valores inteiros não negativos.
    """

    if isinstance(value, bool):

        raise ValueError(
            f"{field_name} possui um valor inválido."
        )

    try:

        converted = int(value)

    except (TypeError, ValueError, OverflowError):

        raise ValueError(
            f"{field_name} precisa ser um número inteiro."
        )

    if str(value).strip() != str(converted):

        raise ValueError(
            f"{field_name} precisa ser um número inteiro válido."
        )

    if converted < 0:

        raise ValueError(
            f"{field_name} não pode ser negativo."
        )

    return converted


# ==================================================
# VALIDAÇÃO DA DISTRIBUIÇÃO MENSAL
# ==================================================

def validate_monthly_distribution(analysis_data):

    """
    Valida a distribuição matemática das horas
    calculada exclusivamente pelo Django.

    A soma das metas mensais deve corresponder
    exatamente ao saldo restante da meta anual.
    """

    if not isinstance(analysis_data, dict):

        raise ValueError(
            "Os dados do planejamento anual são inválidos."
        )

    monthly_targets = analysis_data.get(
        "monthly_targets"
    )

    remaining_minutes = validate_integer(
        analysis_data.get("remaining_minutes"),
        "Saldo restante de horas"
    )

    if not isinstance(monthly_targets, list):

        raise ValueError(
            "A distribuição mensal possui formato inválido."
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
                f"A meta mensal na posição {index} é inválida."
            )

        if "planned_minutes" not in item:

            raise ValueError(
                f"A meta mensal na posição {index} "
                "não possui planned_minutes."
            )

        planned_minutes = validate_integer(
            item["planned_minutes"],
            f"Minutos planejados na posição {index}"
        )

        distributed_minutes += planned_minutes

    difference = (
        remaining_minutes - distributed_minutes
    )

    logger.info(
        "========== VALIDAÇÃO MATEMÁTICA =========="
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
        "Diferença: %s minutos.",
        difference
    )

    logger.info(
        "Quantidade de meses: %s.",
        len(monthly_targets)
    )

    if distributed_minutes != remaining_minutes:

        raise ValueError(
            "A distribuição mensal não corresponde "
            "ao saldo restante da meta anual. "
            f"Saldo: {remaining_minutes} minutos. "
            f"Distribuído: {distributed_minutes} minutos. "
            f"Diferença: {difference} minutos."
        )

    logger.info(
        "Distribuição matemática validada com sucesso."
    )

    return monthly_targets


# ==================================================
# VALIDAÇÃO DOS RESULTADOS DOS AGENTES
# ==================================================

def validate_agent_result(
    result,
    agent_name,
    allowed_statuses=None
):

    """
    Valida o resultado dos agentes.

    SUCCESS:
    Execução concluída normalmente.

    ATTENTION:
    Execução concluída com pontos que merecem atenção.

    FAVORABLE:
    Resultado com avaliação favorável.

    ERROR / FAILED:
    Execução não concluída.
    """

    if not isinstance(result, dict):

        raise ValueError(
            f"{agent_name} retornou um resultado inválido."
        )

    if allowed_statuses is None:

        allowed_statuses = VALID_AGENT_STATUSES

    status = str(
        result.get("status", "")
    ).strip().upper()

    if status not in allowed_statuses:

        logger.error(
            "%s retornou status inválido: %s",
            agent_name,
            status or "NÃO INFORMADO"
        )

        raise ValueError(
            f"{agent_name} não conseguiu concluir sua execução. "
            f"Status recebido: {status or 'NÃO INFORMADO'}."
        )

    if status == "ATTENTION":

        logger.warning(
            "%s concluiu a execução com pontos de atenção.",
            agent_name
        )

    elif status == "FAVORABLE":

        logger.info(
            "%s concluiu a execução com avaliação favorável.",
            agent_name
        )

    else:

        logger.info(
            "%s executado com sucesso.",
            agent_name
        )

    return result


# ==================================================
# EXECUÇÃO PADRONIZADA DOS AGENTES
# ==================================================

def execute_agent(
    agent_function,
    agent_name,
    *args,
    **kwargs
):

    """
    Executa um agente e valida seu resultado.

    Centraliza o tratamento de execução
    e os registros de log.
    """

    logger.info(
        "Iniciando agente: %s",
        agent_name
    )

    result = agent_function(
        *args,
        **kwargs
    )

    result = validate_agent_result(
        result,
        agent_name
    )

    logger.info(
        "Agente finalizado: %s | Status: %s",
        agent_name,
        result.get("status")
    )

    return result


# ==================================================
# COORDINATOR ANUAL
# ==================================================

def coordinate_annual_planning(
    analysis_data,
    previous_strategies=None
):

    """
    Coordena os quatro agentes responsáveis
    pelo planejamento anual de horas.

    RESPONSABILIDADES DO DJANGO:

    - Calcular as horas realizadas.
    - Calcular as horas restantes.
    - Identificar os meses disponíveis.
    - Distribuir matematicamente as horas.
    - Definir as metas mensais oficiais.

    RESPONSABILIDADES DA IA:

    - Interpretar os dados anuais.
    - Desenvolver estratégias variadas.
    - Organizar sugestões de atividades.
    - Elaborar orientações mensais.
    - Avaliar a viabilidade do planejamento.

    DIVERSIDADE ESTRATÉGICA:

    - Identificador único por geração.
    - Histórico de estratégias anteriores.
    - Evitar abordagens repetitivas.
    - Incentivar novas combinações de atividades.

    IMPORTANTE:

    Os agentes não podem recalcular,
    modificar ou substituir as metas
    mensais calculadas pelo Django.
    """

    try:

        # ==========================================
        # 1. INICIALIZAÇÃO
        # ==========================================

        logger.info("=" * 60)

        logger.info(
            "INICIANDO PLANEJAMENTO ANUAL"
        )

        logger.info("=" * 60)

        if not isinstance(analysis_data, dict):

            raise ValueError(
                "Os dados do planejamento anual são inválidos."
            )

        # ==========================================
        # 2. IDENTIFICADOR DA GERAÇÃO
        # ==========================================

        generation_id = uuid.uuid4().hex

        logger.info(
            "Generation ID: %s",
            generation_id
        )

        # ==========================================
        # 3. HISTÓRICO DE ESTRATÉGIAS
        # ==========================================

        if previous_strategies is None:

            previous_strategies = []

        if not isinstance(previous_strategies, list):

            raise ValueError(
                "O histórico de estratégias precisa ser uma lista."
            )

        logger.info(
            "Estratégias anteriores recebidas: %s",
            len(previous_strategies)
        )

        # ==========================================
        # 4. VALIDAÇÃO MATEMÁTICA
        # ==========================================

        monthly_targets = validate_monthly_distribution(
            analysis_data
        )

        remaining_minutes = validate_integer(
            analysis_data.get("remaining_minutes"),
            "Saldo restante de horas"
        )

        logger.info(
            "Distribuição matemática validada."
        )

        # ==========================================
        # 5. ANALYST
        # ==========================================

        analyst_result = execute_agent(

            analyze_annual_planning,

            "Annual Planning Analyst",

            analysis_data

        )

        # ==========================================
        # 6. STRATEGIST
        # ==========================================

        strategy_result = execute_agent(

            generate_annual_strategy,

            "Annual Planning Strategist",

            analysis_data,

            analyst_result,

            previous_strategies=previous_strategies,

            generation_id=generation_id

        )

        strategic_approach = strategy_result.get(
            "strategic_approach",
            "Não informada"
        )

        logger.info(
            "Abordagem estratégica: %s",
            strategic_approach
        )

        # ==========================================
        # 7. SCHEDULE
        # ==========================================

        schedule_result = execute_agent(

            generate_annual_schedule,

            "Annual Schedule Agent",

            analysis_data,

            analyst_result,

            strategy_result

        )

        # ==========================================
        # 8. EVALUATOR
        # ==========================================

        evaluator_result = execute_agent(

            evaluate_annual_plan,

            "Annual Planning Evaluator",

            analysis_data,

            analyst_result,

            strategy_result,

            schedule_result

        )

        # ==========================================
        # 9. CONSOLIDAÇÃO DOS STATUS
        # ==========================================

        agent_results = {

            "analyst": analyst_result,

            "strategy": strategy_result,

            "schedule": schedule_result,

            "evaluator": evaluator_result

        }

        attention_agents = [

            agent_name

            for agent_name, result in agent_results.items()

            if str(
                result.get("status", "")
            ).strip().upper() == "ATTENTION"

        ]

        favorable_agents = [

            agent_name

            for agent_name, result in agent_results.items()

            if str(
                result.get("status", "")
            ).strip().upper() == "FAVORABLE"

        ]

        if attention_agents:

            overall_status = "ATTENTION"

        elif favorable_agents:

            overall_status = "FAVORABLE"

        else:

            overall_status = "SUCCESS"

        # ==========================================
        # 10. RESULTADO CONSOLIDADO
        # ==========================================

        logger.info("=" * 60)

        logger.info(
            "PLANEJAMENTO ANUAL CONCLUÍDO"
        )

        logger.info(
            "Generation ID: %s",
            generation_id
        )

        logger.info(
            "Status geral: %s",
            overall_status
        )

        logger.info(
            "Agentes com atenção: %s",
            attention_agents
        )

        logger.info(
            "Agentes com avaliação favorável: %s",
            favorable_agents
        )

        logger.info(
            "Saldo restante: %s minutos.",
            remaining_minutes
        )

        logger.info(
            "Metas mensais: %s",
            len(monthly_targets)
        )

        logger.info("=" * 60)

        return {

            "generation_id": generation_id,

            "status": overall_status,

            "attention_agents": attention_agents,

            "favorable_agents": favorable_agents,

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