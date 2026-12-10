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


def coordinate_annual_planning(analysis_data):

    """
    Coordena os quatro agentes responsáveis
    pelo planejamento anual de horas.

    Fluxo:

    1. Analista:
       Realiza o diagnóstico do ano de serviço.

    2. Estrategista:
       Desenvolve estratégias com base no diagnóstico.

    3. Distribuidor:
       Organiza a distribuição das horas ao longo
       dos meses e trimestres.

    4. Avaliador:
       Avalia a viabilidade e a coerência do planejamento.

    O Django permanece responsável pelos cálculos
    matemáticos e pelo fornecimento dos dados oficiais.

    Os agentes utilizam IA para interpretação,
    planejamento e recomendações.
    """

    try:

        logger.info(
            "Iniciando coordenação do planejamento anual."
        )

        # ==========================================
        # 1. ANALISTA ANUAL
        # ==========================================

        analyst_result = analyze_annual_planning(
            analysis_data
        )

        # ==========================================
        # 2. ESTRATEGISTA ANUAL
        # ==========================================

        strategy_result = generate_annual_strategy(
            analysis_data,
            analyst_result
        )

        # ==========================================
        # 3. DISTRIBUIDOR DE HORAS
        # ==========================================

        schedule_result = generate_annual_schedule(
            analysis_data,
            analyst_result,
            strategy_result
        )

        # ==========================================
        # 4. AVALIADOR ANUAL
        # ==========================================

        evaluator_result = evaluate_annual_plan(
            analysis_data,
            analyst_result,
            strategy_result,
            schedule_result
        )

        # ==========================================
        # RESULTADO CONSOLIDADO
        # ==========================================

        return {

            "analyst": analyst_result,

            "strategy": strategy_result,

            "schedule": schedule_result,

            "evaluator": evaluator_result

        }

    except Exception:

        logger.exception(
            "Erro durante a coordenação do planejamento anual."
        )

        raise