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
    - Organizar orientações baseadas no desempenho.
    - Organizar estratégias dinâmicas para imprevistos.
    - Organizar ações prioritárias.
    - Organizar a distribuição mensal de horas.
    - Organizar os dias de descanso.
    - Preparar os dados para o template.
    - Evitar incompatibilidade entre os JSONs
      retornados pelo Gemini e a apresentação.

    IMPORTANTE:

    A seleção aleatória das recomendações,
    estratégias, orientações e oportunidades
    é responsabilidade da VIEW, não deste presenter.
    """

    if not isinstance(ai_results, dict):

        logger.error(
            'Presenter recebeu resultados em formato inválido.'
        )

        return None

    # ==================================================
    # RESULTADOS DOS AGENTES
    # ==================================================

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

        return str(value).strip()

    def safe_bool(value):

        return value if isinstance(value, bool) else False

    # ==================================================
    # NORMALIZAÇÃO
    # ==================================================

    analyst = safe_dict(analyst)
    strategy = safe_dict(strategy)
    schedule = safe_dict(schedule)
    evaluator = safe_dict(evaluator)

    # ==================================================
    # FUNÇÃO DE NORMALIZAÇÃO DE CARDS DINÂMICOS
    # ==================================================

    def normalize_dynamic_cards(items, category):

        """
        Normaliza listas de cards dinâmicos.

        Estrutura esperada:

        {
            "title": "Título",
            "description": "Descrição"
        }

        Compatibilidade:

        Também aceita strings retornadas por versões
        anteriores do agente estrategista.

        Elimina itens duplicados.
        """

        items = safe_list(items)

        validated = []

        seen = set()

        for item in items:

            if isinstance(item, dict):

                title = safe_text(
                    item.get('title')
                )

                description = safe_text(
                    item.get('description')
                )

                if not title or not description:
                    continue

            elif isinstance(item, str):

                description = item.strip()

                if not description:
                    continue

                # Compatibilidade com respostas antigas.
                title = category

            else:

                continue

            unique_key = (
                title.casefold(),
                description.casefold()
            )

            if unique_key in seen:
                continue

            seen.add(unique_key)

            validated.append({

                'title': title,

                'description': description,

            })

        logger.info(
            'Presenter: %s cards de %s organizados.',
            len(validated),
            category
        )

        return validated

    # ==================================================
    # AGENTE 1: ANALISTA
    # ==================================================

    analyst_data = {

        'title': safe_text(
            analyst.get(
                'title',
                'Diagnóstico do planejamento mensal'
            )
        ),

        'status': safe_text(
            analyst.get('status', 'ATTENTION')
        ),

        'diagnosis': safe_text(
            analyst.get('diagnosis')
        ),

        'positive_points': safe_list(
            analyst.get('positive_points')
        ),

        'attention_points': safe_list(
            analyst.get('attention_points')
        ),

        'conclusion': safe_text(
            analyst.get('conclusion')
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

    seen_opportunities = set()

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

        elif isinstance(item, str):

            description = item.strip()

            if not description:
                continue

            area = 'Oportunidade ministerial'

        else:

            continue

        unique_key = (
            area.casefold(),
            description.casefold()
        )

        if unique_key in seen_opportunities:
            continue

        seen_opportunities.add(unique_key)

        opportunities.append({

            'area': area,

            'description': description,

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

    seen_recommendations = set()

    for item in raw_recommendations:

        if isinstance(item, dict):

            area = safe_text(
                item.get('area')
            )

            recommendation = safe_text(
                item.get('recommendation')
            )

            reason = safe_text(
                item.get('reason')
            )

            priority = safe_text(
                item.get('priority', 'medium')
            ).lower()

            if not recommendation:
                continue

            if priority not in ('high', 'medium', 'low'):

                priority = 'medium'

            unique_key = (
                area.casefold(),
                recommendation.casefold()
            )

            if unique_key in seen_recommendations:
                continue

            seen_recommendations.add(unique_key)

            recommendations.append({

                'area': area or 'Recomendação ministerial',

                'recommendation': recommendation,

                'reason': reason,

                'priority': priority,

            })

        elif isinstance(item, str):

            recommendation = item.strip()

            if not recommendation:
                continue

            unique_key = (
                'recomendação ministerial',
                recommendation.casefold()
            )

            if unique_key in seen_recommendations:
                continue

            seen_recommendations.add(unique_key)

            recommendations.append({

                'area': 'Recomendação ministerial',

                'recommendation': recommendation,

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

    # --------------------------------------------------
    # ORIENTAÇÕES BASEADAS NO DESEMPENHO
    # --------------------------------------------------

    performance_guidance = normalize_dynamic_cards(

        strategy.get('performance_guidance'),

        'Orientação sobre o desempenho'

    )

    # --------------------------------------------------
    # ESTRATÉGIAS PARA IMPREVISTOS
    # --------------------------------------------------

    contingency_strategies = normalize_dynamic_cards(

        strategy.get('contingency_strategies'),

        'Estratégia para imprevistos'

    )

    # --------------------------------------------------
    # AÇÕES PRIORITÁRIAS
    # --------------------------------------------------

    priority_actions = normalize_dynamic_cards(

        strategy.get('priority_actions'),

        'Ação prioritária'

    )

    # --------------------------------------------------
    # ORIENTAÇÃO PARA DISTRIBUIÇÃO DE HORAS
    # --------------------------------------------------

    distribution_guidance = safe_dict(
        strategy.get('distribution_guidance')
    )

    distribution_guidance_data = {

        'distribution_strategy': safe_text(
            distribution_guidance.get(
                'distribution_strategy'
            )
        ),

        'rest_recommendation': safe_text(
            distribution_guidance.get(
                'rest_recommendation'
            )
        ),

        'flexibility_level': safe_text(
            distribution_guidance.get(
                'flexibility_level',
                'medium'
            )
        ).lower(),

        'workload_guidance': safe_text(
            distribution_guidance.get(
                'workload_guidance'
            )
        ),

        'contingency_guidance': safe_text(
            distribution_guidance.get(
                'contingency_guidance'
            )
        ),

    }

    if distribution_guidance_data['flexibility_level'] not in (
        'high',
        'medium',
        'low'
    ):

        distribution_guidance_data['flexibility_level'] = 'medium'

    # --------------------------------------------------
    # DADOS DO ESTRATEGISTA
    # --------------------------------------------------

    strategy_data = {

        'agent': safe_text(
            strategy.get(
                'agent',
                'Strategic Ministry Consultant'
            )
        ),

        'main_strategy': safe_text(
            strategy.get('strategy_summary')
        ),

        'strategic_analysis': safe_text(
            strategy.get('strategic_analysis')
        ),

        'opportunities': opportunities,

        'intermediate_objectives': safe_list(
            strategy.get('intermediate_objectives')
        ),

        'ministry_recommendations': recommendations,

        # Compatibilidade com estruturas anteriores.
        'recommendations': recommendations,

        # Orientações baseadas no desempenho.
        'performance_guidance': performance_guidance,

        # Estratégias dinâmicas para imprevistos.
        'contingency_strategies': contingency_strategies,

        # Ações prioritárias.
        'priority_actions': priority_actions,

        'final_recommendation': safe_text(
            strategy.get('final_recommendation')
        ),

        'distribution_guidance': distribution_guidance_data,

    }

    # ==================================================
    # AGENTE 3: DISTRIBUIDOR DE HORAS
    # ==================================================

    # --------------------------------------------------
    # DISTRIBUIÇÃO DIÁRIA DE HORAS
    # --------------------------------------------------

    raw_schedule = safe_list(
        schedule.get('schedule')
    )

    daily_schedule = []

    for item in raw_schedule:

        if not isinstance(item, dict):
            continue

        day = safe_text(
            item.get('day')
        )

        planned_hours = safe_text(
            item.get('planned_hours')
        )

        strategy_description = safe_text(
            item.get('strategy')
        )

        if not day or not planned_hours:
            continue

        daily_schedule.append({

            'day': day,

            'planned_hours': planned_hours,

            'strategy': strategy_description,

        })

    # --------------------------------------------------
    # DIAS DE DESCANSO
    # --------------------------------------------------

    raw_rest_days = safe_list(
        schedule.get('rest_days')
    )

    rest_days = []

    for item in raw_rest_days:

        if isinstance(item, dict):

            day = safe_text(
                item.get('day')
            )

            reason = safe_text(
                item.get('reason')
            )

            if not day:
                continue

            rest_days.append({

                'day': day,

                'reason': reason,

            })

        elif isinstance(item, str):

            day = item.strip()

            if not day:
                continue

            rest_days.append({

                'day': day,

                'reason': '',

            })

    # --------------------------------------------------
    # AVALIAÇÃO DOS DESCANSOS
    # --------------------------------------------------

    raw_rest_assessment = safe_dict(
        schedule.get('rest_assessment')
    )

    rest_assessment = {

        'rest_recommended': safe_bool(
            raw_rest_assessment.get(
                'rest_recommended'
            )
        ),

        'reason': safe_text(
            raw_rest_assessment.get('reason')
        ),

        'flexibility_level': safe_text(
            raw_rest_assessment.get(
                'flexibility_level',
                'medium'
            )
        ).lower(),

    }

    if rest_assessment['flexibility_level'] not in (
        'high',
        'medium',
        'low'
    ):

        rest_assessment['flexibility_level'] = 'medium'

    # --------------------------------------------------
    # FLEXIBILIDADE DO PLANEJAMENTO
    # --------------------------------------------------

    raw_flexibility = safe_dict(
        schedule.get('flexibility')
    )

    flexibility = {

        'level': safe_text(
            raw_flexibility.get(
                'level',
                'medium'
            )
        ).lower(),

        'description': safe_text(
            raw_flexibility.get('description')
        ),

        'buffer_guidance': safe_text(
            raw_flexibility.get('buffer_guidance')
        ),

    }

    if flexibility['level'] not in (
        'high',
        'medium',
        'low'
    ):

        flexibility['level'] = 'medium'

    # --------------------------------------------------
    # RECOMENDAÇÕES DO DISTRIBUIDOR
    # --------------------------------------------------

    schedule_recommendations = []

    for item in safe_list(
        schedule.get('recommendations')
    ):

        if isinstance(item, str):

            recommendation = item.strip()

            if recommendation:
                schedule_recommendations.append(
                    recommendation
                )

        elif isinstance(item, dict):

            recommendation = safe_text(
                item.get('recommendation')
            )

            if recommendation:
                schedule_recommendations.append(
                    recommendation
                )

    # --------------------------------------------------
    # DADOS DO DISTRIBUIDOR DE HORAS
    # --------------------------------------------------

    schedule_data = {

        'status': safe_text(
            schedule.get('status')
        ),

        'summary': safe_text(
            schedule.get('schedule_summary')
        ),

        'total_hours_remaining': safe_text(
            schedule.get(
                'total_hours_remaining',
                '00:00'
            )
        ),

        'total_days_available': schedule.get(
            'total_days_available',
            0
        ),

        'total_work_days': schedule.get(
            'total_work_days',
            len(daily_schedule)
        ),

        'total_rest_days': schedule.get(
            'total_rest_days',
            len(rest_days)
        ),

        'daily_average': safe_text(
            schedule.get(
                'daily_average',
                '00:00'
            )
        ),

        'distribution_strategy': safe_text(
            schedule.get('distribution_strategy')
        ),

        'rest_assessment': rest_assessment,

        'schedule': daily_schedule,

        # Compatibilidade com templates anteriores.
        'activities': daily_schedule,

        'rest_days': rest_days,

        'flexibility': flexibility,

        'recommendations': schedule_recommendations,

        'final_message': safe_text(
            schedule.get('final_message')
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

        'approved': safe_bool(
            evaluator.get('approved')
        ),

        'score': score,

        'evaluation': safe_text(
            evaluator.get('evaluation')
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

        'final_recommendation': safe_text(
            evaluator.get('final_recommendation')
        ),

    }

    # ==================================================
    # RESULTADO FINAL PARA A VIEW E O TEMPLATE
    # ==================================================

    final_result = {

        'analyst': analyst_data,

        'strategy': strategy_data,

        'schedule': schedule_data,

        'evaluator': evaluator_data,

    }

    # ==================================================
    # LOGS
    # ==================================================

    logger.info(
        'Presenter finalizado. '
        'Oportunidades: %s | '
        'Recomendações ministeriais: %s | '
        'Orientações de desempenho: %s | '
        'Estratégias para imprevistos: %s | '
        'Ações prioritárias: %s | '
        'Dias planejados: %s | '
        'Dias de descanso: %s',
        len(final_result['strategy']['opportunities']),
        len(final_result['strategy']['ministry_recommendations']),
        len(final_result['strategy']['performance_guidance']),
        len(final_result['strategy']['contingency_strategies']),
        len(final_result['strategy']['priority_actions']),
        len(final_result['schedule']['schedule']),
        len(final_result['schedule']['rest_days'])
    )

    return final_result