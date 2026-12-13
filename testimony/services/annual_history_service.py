import logging

from testimony.models import AnnualPlanningHistory


logger = logging.getLogger(__name__)


# ==================================================
# RECUPERAR HISTÓRICO DE ESTRATÉGIAS
# ==================================================

def get_previous_annual_strategies(
    service_year,
    limit=5
):

    """
    Recupera as últimas estratégias geradas
    para determinado ano de serviço.

    Retorna informações resumidas para que
    o estrategista possa evitar repetições.
    """

    try:

        history = AnnualPlanningHistory.objects.filter(

            service_year=service_year

        ).order_by(

            "-created_at"

        )[:limit]

        previous_strategies = []

        for item in history:

            strategy = item.strategy_data

            previous_strategies.append({

                "strategic_approach": (
                    item.strategic_approach
                ),

                "main_strategy": (
                    strategy.get(
                        "main_strategy",
                        ""
                    )
                ),

                "final_recommendation": (
                    strategy.get(
                        "final_recommendation",
                        ""
                    )
                )

            })

        logger.info(
            "%s estratégias anteriores recuperadas "
            "para o ano de serviço %s.",
            len(previous_strategies),
            service_year
        )

        return previous_strategies

    except Exception:

        logger.exception(
            "Erro ao recuperar histórico de estratégias."
        )

        raise


# ==================================================
# SALVAR NOVA ESTRATÉGIA
# ==================================================

def save_annual_strategy(
    service_year,
    strategy_result,
    generation_id=None
):

    """
    Armazena uma nova estratégia gerada
    pelo Annual Planning Strategist.
    """

    if not isinstance(strategy_result, dict):

        raise ValueError(
            "A estratégia recebida é inválida."
        )

    if strategy_result.get("status") != "SUCCESS":

        raise ValueError(
            "Não é possível armazenar uma estratégia "
            "que não foi concluída com sucesso."
        )

    history = AnnualPlanningHistory.objects.create(

        generation_id=generation_id,

        service_year=service_year,

        strategic_approach=strategy_result.get(
            "strategic_approach",
            "Abordagem não informada"
        ),

        strategy_data=strategy_result

    )

    logger.info(
        "Estratégia anual armazenada: %s",
        history.generation_id
    )

    return history