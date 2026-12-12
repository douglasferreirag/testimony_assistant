
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def present_annual_planning(ai_results):
    """
    Organiza e normaliza os resultados dos quatro agentes
    especializados do planejamento anual.

    Responsabilidades:

    - Normalizar respostas dos agentes de IA.
    - Padronizar estruturas de dados.
    - Preservar informações originais.
    - Normalizar metas mensais.
    - Converter horas para HH:MM.
    - Organizar estratégias e recomendações.
    - Preparar os dados para apresentação no Django.
    - Garantir consistência na estrutura de saída.

    Agentes:

    1. Analyst: diagnóstico anual.
    2. Strategist: estratégia anual.
    3. Schedule: distribuição de horas.
    4. Evaluator: avaliação do planejamento.
    """

    # ==================================================
    # VALIDAÇÃO INICIAL
    # ==================================================

    if not isinstance(ai_results, dict):
        ai_results = {}

    # ==================================================
    # FUNÇÕES AUXILIARES
    # ==================================================

    def normalize_agent(agent):
        return agent if isinstance(agent, dict) else {}

    def normalize_object(value):
        return value if isinstance(value, dict) else {}

    def normalize_list(value):

        if isinstance(value, list):
            return value

        if isinstance(value, tuple):
            return list(value)

        return []

    def get_text(data, *fields, default=""):

        for field in fields:

            value = data.get(field)

            if value is None:
                continue

            if isinstance(value, str):

                value = value.strip()

                if value:
                    return value

            elif isinstance(value, (int, float, Decimal)):

                return str(value)

        return default

    def get_list(data, *fields):

        for field in fields:

            value = data.get(field)

            if isinstance(value, list):
                return value

            if isinstance(value, tuple):
                return list(value)

        return []

    def get_object(data, *fields):

        for field in fields:

            value = data.get(field)

            if isinstance(value, dict):
                return value

        return {}

    def get_first_value(data, fields, default=None):

        for field in fields:

            value = data.get(field)

            if value is not None and value != "":
                return value

        return default

    def normalize_recommendations(items):

        normalized = []

        for item in items:

            if isinstance(item, (dict, str)):

                if isinstance(item, str) and not item.strip():
                    continue

                normalized.append(item)

            elif item is not None:

                normalized.append(str(item))

        return normalized

    # ==================================================
    # NORMALIZAÇÃO DE HORAS
    # ==================================================

    def format_planned_hours(value):
        """
        Converte diferentes representações de horas
        para HH:MM.

        Exemplos:

        15       -> 15:00
        15.5     -> 15:30
        15.25    -> 15:15
        15:30    -> 15:30
        66.23    -> 66:14

        Permite valores superiores a 24 horas.
        """

        if value is None or value == "":
            return "00:00"

        # ----------------------------------------------
        # VALORES NO FORMATO HH:MM
        # ----------------------------------------------

        if isinstance(value, str) and ":" in value:

            try:

                parts = value.strip().split(":")

                if len(parts) != 2:
                    return str(value)

                hours = int(parts[0])
                minutes = int(parts[1])

                if hours < 0 or not 0 <= minutes < 60:
                    return str(value)

                return f"{hours:02d}:{minutes:02d}"

            except (ValueError, TypeError):

                return str(value)

        # ----------------------------------------------
        # VALORES NUMÉRICOS
        # ----------------------------------------------

        try:

            decimal_hours = Decimal(str(value).strip())

            if not decimal_hours.is_finite():
                return str(value)

            total_minutes = int(

                (
                    decimal_hours * Decimal("60")
                ).quantize(
                    Decimal("1"),
                    rounding=ROUND_HALF_UP
                )

            )

            if total_minutes < 0:
                return str(value)

            hours, minutes = divmod(total_minutes, 60)

            return f"{hours:02d}:{minutes:02d}"

        except (
            InvalidOperation,
            ValueError,
            TypeError,
            AttributeError
        ):

            return str(value)

    # ==================================================
    # NORMALIZAÇÃO DAS METAS MENSAIS
    # ==================================================

    def normalize_monthly_targets(schedule):
        """
        Normaliza diferentes estruturas de distribuição
        mensal retornadas pelo Gemini.

        Preserva os campos originais e adiciona os campos
        padronizados utilizados pelo template Django.
        """

        monthly_data = get_first_value(

            schedule,

            [
                "monthly_distribution",
                "monthly_targets",
                "monthly_plan",
                "monthly_schedule",
                "months"
            ],

            default=[]

        )

        # ----------------------------------------------
        # ESTRUTURA ANINHADA
        # ----------------------------------------------

        if isinstance(monthly_data, dict):

            monthly_data = get_first_value(

                monthly_data,

                [
                    "months",
                    "monthly_targets",
                    "distribution",
                    "items"
                ],

                default=[]

            )

        if not isinstance(monthly_data, list):
            return []

        normalized = []

        for item in monthly_data:

            if not isinstance(item, dict):
                continue

            normalized_item = dict(item)

            # ------------------------------------------
            # REFERÊNCIA DO MÊS
            # ------------------------------------------

            month = get_text(

                item,

                "month",
                "month_name",
                "reference",
                "period",
                "month_reference",

                default="-"

            )

            # ------------------------------------------
            # HORAS PLANEJADAS
            # ------------------------------------------

            planned_hours = get_first_value(

                item,

                [
                    "planned_hours",
                    "hours_planned",
                    "hours",
                    "target_hours",
                    "monthly_hours",
                    "recommended_hours",
                    "hours_target"
                ]

            )

            # ------------------------------------------
            # STATUS
            # ------------------------------------------

            status = get_text(

                item,

                "status",
                "month_status",
                "situation"

            )

            # ------------------------------------------
            # OBJETIVO
            # ------------------------------------------

            objective = get_text(

                item,

                "objective",
                "monthly_objective",
                "goal",
                "target"

            )

            # ------------------------------------------
            # JUSTIFICATIVA
            # ------------------------------------------

            justification = get_text(

                item,

                "justification",
                "reason",
                "explanation",
                "rationale",
                "distribution_reason"

            )

            # ------------------------------------------
            # NORMALIZAÇÃO FINAL
            # ------------------------------------------

            normalized_item.update({

                "month": month,

                "status": status.upper(),

                "planned_hours": format_planned_hours(
                    planned_hours
                ),

                "objective": objective,

                "justification": justification

            })

            normalized.append(normalized_item)

        return normalized

    # ==================================================
    # NORMALIZAÇÃO DOS AGENTES
    # ==================================================

    analyst = normalize_agent(
        ai_results.get("analyst")
    )

    strategist = ai_results.get("strategy")

    # Compatibilidade com respostas em lista.

    if isinstance(strategist, list):

        strategist = next(

            (
                item
                for item in strategist
                if isinstance(item, dict)
            ),

            {}

        )

    strategist = normalize_agent(strategist)

    schedule = normalize_agent(
        ai_results.get("schedule")
    )

    evaluator = normalize_agent(
        ai_results.get("evaluator")
    )

    # ==================================================
    # 1. ANALISTA ANUAL
    # ==================================================

    annual_analysis = {

        **analyst,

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

        "strengths": normalize_recommendations(
            get_list(analyst, "strengths")
        ),

        "challenges": normalize_recommendations(
            get_list(analyst, "challenges")
        ),

        "diagnosis": get_text(
            analyst,
            "diagnosis"
        ),

        "conclusion": get_text(
            analyst,
            "conclusion"
        )

    }

    # ==================================================
    # 2. ESTRATEGISTA ANUAL
    # ==================================================

    annual_strategy = {

        **strategist,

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
            "main_strategy",
            "strategy"
        ),

        "objectives": normalize_recommendations(

            get_list(

                strategist,

                "strategic_objectives",
                "objectives"

            )

        ),

        "recommendations": normalize_recommendations(

            get_list(

                strategist,

                "organization_recommendations",
                "recommendations"

            )

        ),

        "potential_challenges": normalize_recommendations(

            get_list(

                strategist,

                "potential_challenges",
                "challenges"

            )

        ),

        "final_recommendation": get_text(

            strategist,

            "final_recommendation",
            "final_assessment"

        )

    }

    # ==================================================
    # 3. DISTRIBUIDOR ANUAL
    # ==================================================

    planning_overview = get_object(

        schedule,

        "planning_overview"

    )

    if not planning_overview:

        planning_overview = {

            "summary": get_text(
                schedule,
                "planning_overview"
            ),

            "distribution_strategy": "",

            "distribution_criteria": ""

        }

    general_distribution = get_object(

        schedule,

        "general_distribution"

    )

    if not general_distribution:

        general_distribution = {

            "completed_hours": None,

            "remaining_planned_hours": None,

            "distribution_observation": ""

        }

    # ----------------------------------------------
    # DISTRIBUIÇÃO MENSAL
    # ----------------------------------------------

    monthly_distribution = normalize_monthly_targets(
        schedule
    )

    # ----------------------------------------------
    # DISTRIBUIÇÃO TRIMESTRAL
    # ----------------------------------------------

    quarterly_distribution = normalize_recommendations(

        get_list(

            schedule,

            "quarterly_objectives",
            "quarterly_targets",
            "quarterly_distribution"

        )

    )

    # ----------------------------------------------
    # RECOMENDAÇÕES ORGANIZACIONAIS
    # ----------------------------------------------

    organization_recommendations = normalize_recommendations(

        get_list(

            schedule,

            "organization_recommendations",
            "recommendations"

        )

    )

    # ----------------------------------------------
    # ORIENTAÇÕES DE ACOMPANHAMENTO
    # ----------------------------------------------

    monitoring_guidelines = normalize_recommendations(

        get_list(

            schedule,

            "monitoring_guidelines",
            "monitoring_recommendations"

        )

    )

    # ----------------------------------------------
    # OBSERVAÇÕES
    # ----------------------------------------------

    planning_observations = normalize_recommendations(

        get_list(

            schedule,

            "planning_observations",
            "observations"

        )

    )

    # ----------------------------------------------
    # RECOMENDAÇÃO FINAL
    # ----------------------------------------------

    schedule_final_recommendation = get_text(

        schedule,

        "final_recommendation",
        "final_assessment"

    )

    annual_schedule = {

        **schedule,

        "planning_overview": {

            **planning_overview,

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

            **general_distribution,

            "completed_hours": format_planned_hours(

                general_distribution.get(
                    "completed_hours"
                )

            ),

            "remaining_planned_hours": format_planned_hours(

                general_distribution.get(
                    "remaining_planned_hours"
                )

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

        "monitoring_guidelines": monitoring_guidelines,

        "observations": planning_observations,

        "final_recommendation": (
            schedule_final_recommendation
        )

    }

    # ==================================================
    # 4. AVALIADOR ANUAL
    # ==================================================

    evaluator_score = evaluator.get("score", 0)

    try:

        evaluator_score = int(evaluator_score)

        evaluator_score = max(
            0,
            min(100, evaluator_score)
        )

    except (ValueError, TypeError, OverflowError):

        evaluator_score = 0

    evaluator_classification = get_text(

        evaluator,

        "evaluation",
        "classification"

    )

    evaluator_approved = (

        evaluator_classification.upper() == "APPROVED"

    )

    evaluator_final_recommendation = get_text(

        evaluator,

        "final_recommendation",
        "final_assessment",
        "overall_assessment",

        default="Avaliação final não informada."

    )

    annual_evaluation = {

        **evaluator,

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

        "feasibility": get_text(
            evaluator,
            "feasibility"
        ),

        "consistency": get_text(
            evaluator,
            "consistency"
        ),

        "strengths": normalize_recommendations(

            get_list(
                evaluator,
                "strengths"
            )

        ),

        "risks": normalize_recommendations(

            get_list(
                evaluator,
                "risks"
            )

        ),

        "inconsistencies": normalize_recommendations(

            get_list(
                evaluator,
                "inconsistencies"
            )

        ),

        "improvements": normalize_recommendations(

            get_list(
                evaluator,
                "improvements"
            )

        ),

        "final_recommendation": (
            evaluator_final_recommendation
        )

    }

    # ==================================================
    # RESULTADO FINAL
    # ==================================================

    return {

        "annual_analysis": annual_analysis,

        "annual_strategy": annual_strategy,

        "annual_schedule": annual_schedule,

        "annual_evaluation": annual_evaluation

    }
