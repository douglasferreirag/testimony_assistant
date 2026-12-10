import logging

from testimony.services.agents.planner.monthly.monthly_planning_analyst import (
    analyze_monthly_planning
)

from testimony.services.agents.planner.monthly.planning_strategist_agent import (
    generate_monthly_strategy
)

from testimony.services.agents.planner.monthly.monthly_schedule_agent import (
    generate_monthly_schedule
)

from testimony.services.agents.planner.monthly.planning_evaluator_agent import (
    evaluate_monthly_plan
)


logger = logging.getLogger(__name__)


def coordinate_monthly_planning(analysis_data):

    logger.info('Iniciando coordenador de planejamento mensal.')

    # ==================================
    # AGENTE 1 - ANALISTA
    # ==================================

    analyst_result = analyze_monthly_planning(
        analysis_data
    )

    logger.info('Agente analista executado.')

    # ==================================
    # AGENTE 2 - ESTRATEGISTA
    # ==================================

    strategy_input = {
        **analysis_data,
        'analyst_result': analyst_result
    }

    strategy_result = generate_monthly_strategy(
        strategy_input
    )

    logger.info('Agente estrategista executado.')

    # ==================================
    # AGENTE 3 - DISTRIBUIDOR
    # ==================================

    schedule_result = {}

    if analysis_data.get('planning_days', 0) > 0:

        schedule_input = {
            **analysis_data,
            'analyst_result': analyst_result,
            'strategy_result': strategy_result
        }

        schedule_result = generate_monthly_schedule(
            schedule_input
        )

        logger.info('Agente distribuidor executado.')

    else:

        logger.info(
            'Distribuidor não executado: nenhum dia disponível.'
        )

    # ==================================
    # CONSOLIDAÇÃO DOS RESULTADOS
    # ==================================

    planning_data = {

        'analysis': analyst_result,

        'strategy': strategy_result,

        'schedule': schedule_result,

    }

    # ==================================
    # AGENTE 4 - AVALIADOR
    # ==================================

    evaluator_result = evaluate_monthly_plan(
        analysis_data,
        planning_data
    )

    logger.info('Agente avaliador executado.')

    # ==================================
    # RESULTADO FINAL
    # ==================================

    logger.info('Planejamento mensal concluído.')

    return {

        'analyst': analyst_result,

        'strategy': strategy_result,

        'schedule': schedule_result,

        'evaluator': evaluator_result,

    }