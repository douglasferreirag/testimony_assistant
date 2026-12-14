
import logging

logger = logging.getLogger(__name__)


def present_monthly_planning(ai_results):

    """
    Organiza os resultados dos quatro agentes de IA
    para apresentação no template Django.

    Responsabilidades:

    - Normalizar os resultados dos agentes.
    - Padronizar os nomes dos campos.
    - Adaptar a estrutura do estrategista.
    - Preservar as recomendações ministeriais.
    - Organizar oportunidades identificadas.
    - Organizar recomendações em estruturas legíveis.
    - Preparar os dados para o template.
    - Evitar incompatibilidade entre os JSONs
      retornados pelo Gemini e a apresentação.
    """

    if not isinstance(ai_results, dict):

        logger.error(
            'Presenter recebeu resultados em formato inválido.'
        )

        return None

    analyst = ai_results.get('analyst') or {}
    strategy = ai_results.get('strategy') or {}
    schedule = ai_results.get('schedule') or {}
    evaluator = ai_results.get('evaluator') or {}

    # ==================================================
    # FUNÇÕES AUXILIARES
    # ==================================================

    def safe_list(value):

        return value if isinstance(value, list) else []

    def safe_dict(value):

        return value if isinstance(value, dict) else {}

    def safe_text(value):

        if value is None:
            return ''

        if isinstance(value, str):
            return value.strip()

        return str(value)

    # ==================================================
    # NORMALIZAÇÃO DOS RESULTADOS
    # ==================================================

    analyst = safe_dict(analyst)
    strategy = safe_dict(strategy)
    schedule = safe_dict(schedule)
    evaluator = safe_dict(evaluator)

    # ==================================================
    # AGENTE 1: ANALISTA
    # ==================================================

    analyst_data = {

        'title': analyst.get(
            'title',
            'Diagnóstico do planejamento mensal'
        ),

        'status': analyst.get(
            'status',
            'ATTENTION'
        ),

        'diagnosis': analyst.get(
            'diagnosis',
            ''
        ),

        'positive_points': safe_list(
            analyst.get('positive_points')
        ),

        'attention_points': safe_list(
            analyst.get('attention_points')
        ),

        'conclusion': analyst.get(
            'conclusion',
            ''
        ),

    }

    # ==================================================
    # AGENTE 2: ESTRATEGISTA
    # ==================================================

    # --------------------------------------------------
    # OPORTUNIDADES IDENTIFICADAS
    # --------------------------------------------------

    raw_opportunities = safe_list(
        strategy.get('opportunities')
    )

    opportunities = []

    for item in raw_opportunities:

        if isinstance(item, dict):

            area = safe_text(
                item.get('area')
            )

            description = safe_text(
                item.get('description')
            )

            if not area or not description:
                continue

            opportunities.append({

                'area': area,

                'description': description

            })

        elif isinstance(item, str):

            if not item.strip():
                continue

            opportunities.append({

                'area': 'Oportunidade ministerial',

                'description': item.strip()

            })

    logger.info(
        'Presenter: %s oportunidades ministeriais organizadas.',
        len(opportunities)
    )

    # --------------------------------------------------
    # RECOMENDAÇÕES MINISTERIAIS
    # --------------------------------------------------

    raw_recommendations = strategy.get(
        'ministry_recommendations'
    )

    if not isinstance(raw_recommendations, list):

        raw_recommendations = strategy.get(
            'recommendations',
            []
        )

    raw_recommendations = safe_list(
        raw_recommendations
    )

    recommendations = []

    for item in raw_recommendations:

        if isinstance(item, dict):

            recommendation = safe_text(
                item.get('recommendation')
            )

            if not recommendation:
                continue

            recommendations.append({

                'area': safe_text(
                    item.get(
                        'area',
                        'Recomendação ministerial'
                    )
                ),

                'recommendation': recommendation,

                'reason': safe_text(
                    item.get('reason')
                ),

                'priority': safe_text(
                    item.get('priority', 'medium')
                ).lower(),

            })

        elif isinstance(item, str):

            if not item.strip():
                continue

            recommendations.append({

                'area': 'Recomendação ministerial',

                'recommendation': item.strip(),

                'reason': '',

                'priority': 'medium',

            })

    logger.info(
        'Presenter: %s recomendações ministeriais organizadas.',
        len(recommendations)
    )

    if not recommendations:

        logger.warning(
            'Presenter recebeu zero recomendações ministeriais. '
            'Verifique o retorno do agente estrategista.'
        )

    # ==================================================
    # DADOS DO ESTRATEGISTA
    # ==================================================

    strategy_data = {

        'agent': strategy.get(
            'agent',
            'Strategic Ministry Consultant'
        ),

        'main_strategy': strategy.get(
            'strategy_summary',
            ''
        ),

        'strategic_analysis': strategy.get(
            'strategic_analysis',
            ''
        ),

        'opportunities': opportunities,

        'intermediate_objectives': safe_list(
            strategy.get('intermediate_objectives')
        ),

        'ministry_recommendations': recommendations,

        'recommendations': recommendations,

        'contingency_strategies': safe_list(
            strategy.get('contingency_strategies')
        ),

        'priority_actions': safe_list(
            strategy.get('priority_actions')
        ),

        'final_recommendation': strategy.get(
            'final_recommendation',
            ''
        ),

    }

    # ==================================================
    # AGENTE 3: DISTRIBUIDOR
    # ==================================================

    schedule_data = {

        'status': schedule.get(
            'status',
            ''
        ),

        'summary': schedule.get(
            'schedule_summary',
            ''
        ),

        'daily_average': schedule.get(
            'daily_average',
            '00:00'
        ),

        'total_hours_remaining': schedule.get(
            'total_hours_remaining',
            '00:00'
        ),

        'activities': safe_list(
            schedule.get('schedule')
        ),

        'recommendations': safe_list(
            schedule.get('recommendations')
        ),

        'final_message': schedule.get(
            'final_message',
            ''
        ),

    }

    # ==================================================
    # AGENTE 4: AVALIADOR
    # ==================================================

    score = evaluator.get(
        'score',
        0
    )

    evaluator_data = {

        'approved': evaluator.get(
            'approved',
            False
        ),

        'score': score,

        'evaluation': evaluator.get(
            'evaluation',
            ''
        ),

        'strengths': safe_list(
            evaluator.get('strengths')
        ),

        'risks': safe_list(
            evaluator.get('risks')
        ),

        'improvements': safe_list(
            evaluator.get('improvements')
        ),

        'final_recommendation': evaluator.get(
            'final_recommendation',
            ''
        ),

    }

    # ==================================================
    # RESULTADO FINAL PARA O TEMPLATE
    # ==================================================

    final_result = {

        'analyst': analyst_data,

        'strategy': strategy_data,

        'schedule': schedule_data,

        'evaluator': evaluator_data,

    }

    logger.info(
        'Presenter finalizado. '
        'Oportunidades: %s | Recomendações: %s',
        len(final_result['strategy']['opportunities']),
        len(final_result['strategy']['ministry_recommendations'])
    )

    return final_result
