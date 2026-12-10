
import json
import logging

from django.conf import settings

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


# ==================================================
# CONTEXTO MINISTERIAL
# ==================================================

MINISTRY_CONTEXT = """

CONTEXTO MINISTERIAL:

Você é um agente especializado na avaliação
de planejamentos anuais das horas ministeriais
das Testemunhas de Jeová.

Considere as seguintes premissas:

1. O ano de serviço começa em setembro
   e termina em agosto do ano seguinte.

2. O planejamento considera os 12 meses
   do ano de serviço.

3. As horas representam uma dimensão da
   participação ministerial.

4. A regularidade e a organização são
   aspectos importantes.

5. O planejamento deve respeitar as
   circunstâncias individuais.

6. Evite comparações competitivas,
   cobranças excessivas e julgamentos pessoais.

7. Utilize linguagem respeitosa,
   equilibrada e encorajadora.

8. Não invente orientações organizacionais,
   metas oficiais ou exigências.

"""


# ==================================================
# CLIENT GEMINI
# ==================================================

def _get_gemini_client():

    api_key = settings.AI_SETTINGS["GEMINI_API_KEY"]

    return genai.Client(api_key=api_key)


# ==================================================
# ANNUAL PLANNING EVALUATOR
# ==================================================

def evaluate_annual_plan(
    analysis_data,
    analyst_results,
    strategist_results,
    schedule_results
):

    """
    Avalia a consistência e a viabilidade
    do planejamento anual das horas ministeriais.

    Responsabilidades:

    - Avaliar o diagnóstico.
    - Avaliar a estratégia.
    - Avaliar a distribuição das horas.
    - Identificar pontos fortes.
    - Identificar riscos.
    - Identificar inconsistências.
    - Apresentar oportunidades de melhoria.
    - Produzir uma avaliação final.

    O Django é responsável pelos cálculos.
    O Gemini é responsável pela avaliação.
    """

    try:

        client = _get_gemini_client()

        model = settings.AI_SETTINGS.get(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        prompt = f"""

{MINISTRY_CONTEXT}


==================================================
PAPEL DO AGENTE
==================================================

Você é o ANNUAL PLANNING EVALUATOR.

Sua especialidade é avaliar a qualidade,
a coerência e a viabilidade de planejamentos
anuais das horas ministeriais.

Você receberá os resultados de três agentes:

1. Annual Planning Analyst.
2. Annual Planning Strategist.
3. Annual Schedule Agent.

Sua missão é realizar uma avaliação
independente e criteriosa do trabalho
desenvolvido pelos agentes anteriores.


==================================================
DADOS DO ANO DE SERVIÇO
==================================================

{json.dumps(analysis_data, ensure_ascii=False, indent=2, default=str)}


==================================================
DIAGNÓSTICO DO ANALISTA
==================================================

{json.dumps(analyst_results, ensure_ascii=False, indent=2, default=str)}


==================================================
ESTRATÉGIA DO PLANEJADOR
==================================================

{json.dumps(strategist_results, ensure_ascii=False, indent=2, default=str)}


==================================================
DISTRIBUIÇÃO DO PLANEJAMENTO
==================================================

{json.dumps(schedule_results, ensure_ascii=False, indent=2, default=str)}


==================================================
CRITÉRIOS DE AVALIAÇÃO
==================================================

1. VIABILIDADE

Avalie se o planejamento:

- Apresenta objetivos alcançáveis.
- Considera os meses restantes.
- Respeita os dados disponíveis.
- Evita sobrecarga desnecessária.
- Apresenta flexibilidade diante das circunstâncias.

2. CONSISTÊNCIA

Avalie se:

- O diagnóstico corresponde aos dados.
- A estratégia está alinhada ao diagnóstico.
- A distribuição respeita a estratégia.
- Os objetivos são coerentes.
- Existe continuidade lógica entre os três agentes.

3. PONTOS FORTES

Identifique os aspectos positivos
do planejamento.

Considere:

- Organização.
- Regularidade.
- Distribuição equilibrada.
- Coerência estratégica.
- Adequação às circunstâncias.

4. RISCOS IDENTIFICADOS

Identifique possíveis problemas, como:

- Metas excessivamente ambiciosas.
- Concentração desnecessária de horas.
- Falta de flexibilidade.
- Dependência de compensações futuras.
- Objetivos incompatíveis com os dados.

Não invente riscos quando não existirem.

5. INCONSISTÊNCIAS

Identifique possíveis contradições entre:

- Dados do Django.
- Diagnóstico.
- Estratégia.
- Distribuição das horas.

Se encontrar inconsistências matemáticas,
indique que precisam ser verificadas pelo Django.

6. MELHORIAS SUGERIDAS

Apresente recomendações específicas
para melhorar a qualidade do planejamento.

As recomendações devem ser práticas,
realistas e compatíveis com os dados.


==================================================
REGRAS OBRIGATÓRIAS
==================================================

- Não refaça cálculos matemáticos.
- Não altere os valores do Django.
- Não invente informações.
- Não crie um novo planejamento.
- Não substitua a estratégia do segundo agente.
- Não produza uma nova distribuição mensal.
- Não faça julgamentos pessoais.
- Não considere quantidade de horas como
  medida de espiritualidade.
- Não aprove automaticamente um planejamento
  apenas porque os agentes anteriores
  retornaram SUCCESS.
- Diferencie ausência de informação
  de ausência de problemas.
- Não invente pontos fortes, riscos
  ou inconsistências sem fundamentação.


==================================================
CLASSIFICAÇÃO FINAL
==================================================

APPROVED:

Quando o planejamento apresenta coerência
e não possui problemas relevantes.

APPROVED_WITH_RESERVATIONS:

Quando o planejamento é aproveitável,
mas possui pontos que precisam de atenção.

REQUIRES_REVISION:

Quando existem inconsistências relevantes
que comprometem a qualidade do planejamento.


==================================================
PONTUAÇÃO
==================================================

Atribua uma pontuação de 0 a 100,
considerando:

- Viabilidade.
- Consistência.
- Qualidade da estratégia.
- Distribuição das horas.
- Coerência entre os agentes.

A pontuação deve refletir a qualidade
do planejamento, não a espiritualidade
ou o valor pessoal do participante.

Não atribua pontuação máxima automaticamente.


==================================================
FORMATO DE RESPOSTA
==================================================

Retorne exclusivamente um JSON válido,
sem markdown ou explicações externas.

Utilize exatamente esta estrutura:

{{
    "agent": "Annual Planning Evaluator",

    "status": "SUCCESS",

    "evaluation": "APPROVED",

    "score": 90,

    "feasibility": "Avaliação da viabilidade do planejamento.",

    "consistency": "Avaliação da consistência entre os agentes.",

    "strengths": [
        "Ponto forte identificado."
    ],

    "risks": [
        "Risco identificado."
    ],

    "inconsistencies": [
        "Inconsistência identificada."
    ],

    "improvements": [
        "Melhoria recomendada."
    ],

    "final_recommendation": "Conclusão geral da avaliação."
}}

"""

        response = client.models.generate_content(

            model=model,

            contents=prompt,

            config=types.GenerateContentConfig(

                temperature=0.2,

                response_mime_type="application/json",

                response_schema={

                    "type": "OBJECT",

                    "properties": {

                        "agent": {
                            "type": "STRING"
                        },

                        "status": {
                            "type": "STRING"
                        },

                        "evaluation": {
                            "type": "STRING"
                        },

                        "score": {
                            "type": "INTEGER"
                        },

                        "feasibility": {
                            "type": "STRING"
                        },

                        "consistency": {
                            "type": "STRING"
                        },

                        "strengths": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            }
                        },

                        "risks": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            }
                        },

                        "inconsistencies": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            }
                        },

                        "improvements": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            }
                        },

                        "final_recommendation": {
                            "type": "STRING"
                        }

                    },

                    "required": [
                        "agent",
                        "status",
                        "evaluation",
                        "score",
                        "feasibility",
                        "consistency",
                        "strengths",
                        "risks",
                        "inconsistencies",
                        "improvements",
                        "final_recommendation"
                    ]

                }

            )

        )

        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError(
                "A resposta do Gemini não possui o formato esperado."
            )

        if result.get("status") != "SUCCESS":
            raise ValueError(
                "O avaliador não retornou status SUCCESS."
            )

        logger.info(
            "Annual Planning Evaluator executado com sucesso."
        )

        return result

    except Exception as error:

        logger.exception(
            "Erro ao executar Annual Planning Evaluator: %s",
            error
        )

        return {

            "agent": "Annual Planning Evaluator",

            "status": "ERROR",

            "evaluation": "REQUIRES_REVISION",

            "score": 0,

            "feasibility": (
                "Não foi possível avaliar a viabilidade "
                "do planejamento."
            ),

            "consistency": (
                "Não foi possível avaliar a consistência "
                "entre os agentes."
            ),

            "strengths": [],

            "risks": [
                "A avaliação não pôde ser concluída."
            ],

            "inconsistencies": [],

            "improvements": [
                "Verificar a execução do agente e "
                "realizar uma nova avaliação."
            ],

            "final_recommendation": (
                "Não foi possível aprovar o planejamento "
                "sem concluir sua avaliação."
            )

        }
