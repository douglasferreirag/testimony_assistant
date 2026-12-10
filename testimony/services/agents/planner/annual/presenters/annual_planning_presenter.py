def present_annual_planning(ai_results):

    """
    Organiza os resultados dos quatro agentes de IA
    para apresentação no template Django.

    Responsabilidades:

    - Normalizar os resultados dos agentes.
    - Padronizar os nomes dos campos.
    - Organizar estratégias anuais.
    - Preparar a distribuição anual de horas.
    - Organizar a avaliação do planejamento.
    - Preservar as informações produzidas pelos agentes.
    - Evitar incompatibilidades entre os JSONs
      retornados pelo Gemini.
    - Preparar os dados para apresentação no Django.
    """

    if not isinstance(ai_results, dict):
        ai_results = {}

    # ==========================================
    # FUNÇÕES AUXILIARES DE NORMALIZAÇÃO
    # ==========================================

    def normalize_agent(agent):

        return agent if isinstance(agent, dict) else {}

    def normalize_object(value):

        return value if isinstance(value, dict) else {}

    def normalize_list(value):

        return value if isinstance(value, list) else []

    def get_text(data, field):

        value = data.get(field, "")

        if isinstance(value, str):
            return value

        if value is None:
            return ""

        return str(value)

    def get_list(data, field):

        return normalize_list(
            data.get(field)
        )

    def get_object(data, field):

        return normalize_object(
            data.get(field)
        )

    def normalize_recommendations(items):

        """
        Normaliza recomendações retornadas
        pelos agentes.

        Aceita textos simples e objetos.
        """

        normalized = []

        for item in items:

            if isinstance(item, dict):
                normalized.append(item)

            elif isinstance(item, str):
                normalized.append(item)

        return normalized

    # ==========================================
    # 1. ANALISTA ANUAL
    # ==========================================

    analyst = normalize_agent(
        ai_results.get("analyst")
    )

    # ==========================================
    # 2. ESTRATEGISTA ANUAL
    # ==========================================

    strategist = normalize_agent(
        ai_results.get("strategy")
    )

    # ==========================================
    # 3. DISTRIBUIDOR ANUAL
    # ==========================================

    schedule = normalize_agent(
        ai_results.get("schedule")
    )

    # ==========================================
    # 4. AVALIADOR ANUAL
    # ==========================================

    evaluator = normalize_agent(
        ai_results.get("evaluator")
    )

    # ==========================================
    # NORMALIZAÇÃO DA ESTRATÉGIA
    # ==========================================

    if isinstance(strategist, list):

        strategist = (
            strategist[0]
            if strategist and isinstance(strategist[0], dict)
            else {}
        )

    # ==========================================
    # NORMALIZAÇÃO DA DISTRIBUIÇÃO GERAL
    # ==========================================

    planning_overview = get_object(
        schedule,
        "planning_overview"
    )

    general_distribution = get_object(
        schedule,
        "general_distribution"
    )

    # Compatibilidade com versões anteriores.

    if not planning_overview:

        planning_overview = {

            "summary": get_text(
                schedule,
                "planning_overview"
            ),

            "distribution_strategy": "",

            "distribution_criteria": ""

        }

    if not general_distribution:

        general_distribution = {

            "completed_hours": None,

            "remaining_planned_hours": None,

            "distribution_observation": ""

        }

    # ==========================================
    # NORMALIZAÇÃO DAS METAS MENSAIS
    # ==========================================

    monthly_distribution = normalize_recommendations(

        get_list(
            schedule,
            "monthly_distribution"
        )

    )

    # ==========================================
    # NORMALIZAÇÃO DAS METAS TRIMESTRAIS
    # ==========================================

    quarterly_distribution = normalize_recommendations(

        get_list(
            schedule,
            "quarterly_objectives"
        )

    )

    # ==========================================
    # NORMALIZAÇÃO DAS RECOMENDAÇÕES
    # ==========================================

    organization_recommendations = normalize_recommendations(

        get_list(
            schedule,
            "organization_recommendations"
        )

    )

    # ==========================================
    # NORMALIZAÇÃO DO ACOMPANHAMENTO
    # ==========================================

    monitoring_guidelines = normalize_recommendations(

        get_list(
            schedule,
            "monitoring_guidelines"
        )

    )

    # ==========================================
    # NORMALIZAÇÃO DAS OBSERVAÇÕES
    # ==========================================

    planning_observations = normalize_recommendations(

        get_list(
            schedule,
            "planning_observations"
        )

    )

    # ==========================================
    # CONCLUSÃO DO DISTRIBUIDOR
    # ==========================================

    schedule_final_recommendation = get_text(
        schedule,
        "final_recommendation"
    )

    # ==========================================
    # NORMALIZAÇÃO DO AVALIADOR
    # ==========================================

    evaluator_score = evaluator.get("score", 0)

    try:

        evaluator_score = int(evaluator_score)

    except (ValueError, TypeError):

        evaluator_score = 0

    evaluator_classification = get_text(
        evaluator,
        "evaluation"
    )

    evaluator_approved = (
        evaluator_classification == "APPROVED"
    )

    evaluator_feasibility = get_text(
        evaluator,
        "feasibility"
    )

    evaluator_consistency = get_text(
        evaluator,
        "consistency"
    )

    evaluator_strengths = normalize_recommendations(
        get_list(
            evaluator,
            "strengths"
        )
    )

    evaluator_risks = normalize_recommendations(
        get_list(
            evaluator,
            "risks"
        )
    )

    evaluator_inconsistencies = normalize_recommendations(
        get_list(
            evaluator,
            "inconsistencies"
        )
    )

    evaluator_improvements = normalize_recommendations(
        get_list(
            evaluator,
            "improvements"
        )
    )

    # Compatibilidade com versões anteriores
    # do avaliador.

    evaluator_final_recommendation = (

        get_text(
            evaluator,
            "final_recommendation"
        )

        or get_text(
            evaluator,
            "final_assessment"
        )

        or get_text(
            evaluator,
            "overall_assessment"
        )

        or "Avaliação final não informada."

    )

    # ==========================================
    # 5. RESULTADO ORGANIZADO
    # ==========================================

    return {

        # ======================================
        # ANÁLISE ANUAL
        # ======================================

        "annual_analysis": {

            "agent": get_text(
                analyst,
                "agent"
            ),

            "status": get_text(
                analyst,
                "status"
            ),

            "title": get_text(
                analyst,
                "title"
            ),

            "summary": get_text(
                analyst,
                "summary"
            ),

            "performance": get_text(
                analyst,
                "performance"
            ),

            "strengths": get_list(
                analyst,
                "strengths"
            ),

            "challenges": get_list(
                analyst,
                "challenges"
            ),

            "diagnosis": get_text(
                analyst,
                "diagnosis"
            ),

            "conclusion": get_text(
                analyst,
                "conclusion"
            )

        },

        # ======================================
        # ESTRATÉGIA ANUAL
        # ======================================

        "annual_strategy": {

            "agent": get_text(
                strategist,
                "agent"
            ),

            "status": get_text(
                strategist,
                "status"
            ),

            "main_strategy": get_text(
                strategist,
                "main_strategy"
            ),

            "objectives": get_list(
                strategist,
                "strategic_objectives"
            ),

            "recommendations": get_list(
                strategist,
                "organization_recommendations"
            ),

            "potential_challenges": get_list(
                strategist,
                "potential_challenges"
            ),

            "final_recommendation": get_text(
                strategist,
                "final_recommendation"
            )

        },

        # ======================================
        # DISTRIBUIÇÃO ANUAL
        # ======================================

        "annual_schedule": {

            "planning_overview": {

                "summary": get_text(
                    planning_overview,
                    "summary"
                ),

                "distribution_strategy": get_text(
                    planning_overview,
                    "distribution_strategy"
                ),

                "distribution_criteria": get_text(
                    planning_overview,
                    "distribution_criteria"
                )

            },

            "general_distribution": {

                "completed_hours": general_distribution.get(
                    "completed_hours"
                ),

                "remaining_planned_hours": general_distribution.get(
                    "remaining_planned_hours"
                ),

                "distribution_observation": get_text(
                    general_distribution,
                    "distribution_observation"
                )

            },

            "monthly_targets": monthly_distribution,

            "quarterly_targets": quarterly_distribution,

            "organization_recommendations": (
                organization_recommendations
            ),

            "monitoring_guidelines": (
                monitoring_guidelines
            ),

            "observations": planning_observations,

            "final_recommendation": (
                schedule_final_recommendation
            )

        },

        # ======================================
        # AVALIAÇÃO ANUAL
        # ======================================

        "annual_evaluation": {

            "agent": get_text(
                evaluator,
                "agent"
            ),

            "status": get_text(
                evaluator,
                "status"
            ),

            "evaluation": evaluator_classification,

            "score": evaluator_score,

            "approved": evaluator_approved,

            "feasibility": evaluator_feasibility,

            "consistency": evaluator_consistency,

            "strengths": evaluator_strengths,

            "risks": evaluator_risks,

            "inconsistencies": evaluator_inconsistencies,

            "improvements": evaluator_improvements,

            "final_recommendation": (
                evaluator_final_recommendation
            )

        }

    }
