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

    logger.info(
        'Iniciando coordenador de planejamento mensal.'
    )

    # ==================================
    # AGENTE 1 - ANALISTA
    # ==================================

    analyst_result = analyze_monthly_planning(
        analysis_data
    )

    if not isinstance(analyst_result, dict):
        analyst_result = {}

        logger.warning(
            'O agente analista não retornou um resultado válido.'
        )

    logger.info(
        'Agente analista executado.'
    )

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

    if not isinstance(strategy_result, dict):
        strategy_result = {}

        logger.warning(
            'O agente estrategista não retornou um resultado válido.'
        )

    logger.info(
        'Agente estrategista executado.'
    )

    # ==================================
    # ORIENTAÇÃO ESTRATÉGICA
    # ==================================

    distribution_guidance = strategy_result.get(
        'distribution_guidance',
        {}
    )

    if not isinstance(distribution_guidance, dict):
        distribution_guidance = {}

        logger.warning(
            'Orientação estratégica de distribuição inválida.'
        )

    # ==================================
    # AGENTE 3 - DISTRIBUIDOR DE HORAS
    # ==================================

    schedule_result = {}

    planning_days = analysis_data.get(
        'planning_days',
        0
    )

    if planning_days > 0:

        schedule_input = {
            **analysis_data,

            # Resultado do analista
            'analyst_result': analyst_result,

            # Resultado completo do estrategista
            'strategy_result': strategy_result,

            # Orientação específica para distribuição de horas
            'distribution_guidance': distribution_guidance,
        }

        schedule_result = generate_monthly_schedule(
            schedule_input
        )

        if not isinstance(schedule_result, dict):
            schedule_result = {}

            logger.warning(
                'O distribuidor não retornou um resultado válido.'
            )

        logger.info(
            'Agente distribuidor de horas executado.'
        )

    else:

        logger.info(
            'Distribuidor não executado: nenhum dia disponível.'
        )

        schedule_result = {
            'status': 'unavailable',
            'schedule_summary': (
                'Não existem dias disponíveis para distribuir '
                'as horas restantes.'
            ),
            'total_hours_remaining': '00:00',
            'total_days_available': 0,
            'total_work_days': 0,
            'total_rest_days': 0,
            'daily_average': '00:00',
            'distribution_strategy': (
                'Não foi possível elaborar uma distribuição '
                'de horas para este período.'
            ),
            'rest_assessment': {
                'rest_recommended': False,
                'reason': (
                    'Não existem dias disponíveis no período '
                    'de planejamento.'
                ),
                'flexibility_level': 'low'
            },
            'schedule': [],
            'rest_days': [],
            'flexibility': {
                'level': 'low',
                'description': (
                    'Não há dias disponíveis para estabelecer '
                    'uma distribuição flexível.'
                ),
                'buffer_guidance': (
                    'Revise o período de planejamento.'
                )
            },
            'recommendations': [],
            'final_message': (
                'Revise os dias disponíveis para elaborar '
                'um planejamento de horas.'
            )
        }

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

    if not isinstance(evaluator_result, dict):
        evaluator_result = {}

        logger.warning(
            'O agente avaliador não retornou um resultado válido.'
        )

    logger.info(
        'Agente avaliador executado.'
    )

    # ==================================
    # RESULTADO FINAL
    # ==================================

    logger.info(
        'Planejamento mensal concluído.'
    )

    return {

        'analyst': analyst_result,

        'strategy': strategy_result,

        'schedule': schedule_result,

        'evaluator': evaluator_result,

    }