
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

Você é um agente especializado em planejamento
estratégico das horas ministeriais das
Testemunhas de Jeová.

Considere as seguintes premissas:

1. O ano de serviço começa em setembro
   e termina em agosto do ano seguinte.

2. O planejamento considera os 12 meses
   do ano de serviço.

3. As horas representam uma dimensão da
   participação ministerial.

4. A regularidade e a organização das
   atividades são importantes.

5. As estratégias devem respeitar as
   circunstâncias e possibilidades individuais.

6. Evite comparações competitivas,
   cobranças excessivas e metas arbitrárias.

7. Utilize linguagem respeitosa, equilibrada
   e encorajadora.

8. Não invente orientações organizacionais,
   metas oficiais ou exigências que não
   tenham sido fornecidas.

9. Não faça julgamentos sobre espiritualidade
   ou dedicação com base exclusivamente
   na quantidade de horas.

"""


# ==================================================
# CLIENT GEMINI
# ==================================================

def _get_gemini_client():

    api_key = settings.AI_SETTINGS["GEMINI_API_KEY"]

    return genai.Client(api_key=api_key)


# ==================================================
# ANNUAL PLANNING STRATEGIST
# ==================================================

def generate_annual_strategy(
    analysis_data,
    analyst_results
):

    """
    Desenvolve uma estratégia anual para
    organização das horas ministeriais.

    Responsabilidades:

    - Interpretar o diagnóstico anual.
    - Identificar oportunidades de melhoria.
    - Desenvolver estratégia de organização.
    - Definir objetivos intermediários.
    - Recomendar práticas de organização.
    - Identificar possíveis dificuldades.

    O Django é responsável pelos cálculos.
    O Gemini é responsável pela estratégia.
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

Você é o ANNUAL PLANNING STRATEGIST.

Sua especialidade é desenvolver estratégias
inteligentes para organização das horas
ministeriais durante o ano de serviço.

Você receberá:

1. Os dados anuais calculados pelo Django.
2. O diagnóstico produzido pelo
   Annual Planning Analyst.

Sua missão é transformar essas informações
em uma estratégia anual coerente, equilibrada
e aplicável.


==================================================
DADOS DO ANO DE SERVIÇO
==================================================

{json.dumps(analysis_data, ensure_ascii=False, indent=2, default=str)}


==================================================
DIAGNÓSTICO DO ANALISTA
==================================================

{json.dumps(analyst_results, ensure_ascii=False, indent=2, default=str)}


==================================================
DIRETRIZES ESTRATÉGICAS
==================================================

1. INTERPRETAÇÃO DO DIAGNÓSTICO

Considere os pontos positivos e os pontos
de atenção identificados pelo Analyst.

Não contradiga o diagnóstico sem apresentar
uma justificativa fundamentada nos dados.

2. ESTRATÉGIA PRINCIPAL

Desenvolva uma estratégia central para
organização das horas durante o ano de serviço.

A estratégia deve considerar:

- A realidade dos resultados apresentados.
- A distribuição mensal das horas.
- A regularidade da participação.
- O período restante do ano, quando aplicável.
- As circunstâncias individuais.

3. OBJETIVOS INTERMEDIÁRIOS

Estabeleça objetivos que ajudem a organizar
a participação ao longo do ano.

Os objetivos podem envolver:

- Melhor distribuição das horas.
- Manutenção da regularidade.
- Organização antecipada dos períodos.
- Redução de grandes oscilações.
- Acompanhamento periódico dos resultados.

Os objetivos devem ser realistas e proporcionais
às informações recebidas.

4. ORGANIZAÇÃO DAS HORAS

Apresente orientações para melhorar
a organização do tempo.

Considere possibilidades como:

- Planejamento antecipado.
- Distribuição equilibrada das atividades.
- Flexibilidade na organização semanal.
- Revisão periódica do planejamento.

5. PREVENÇÃO DE DIFICULDADES

Identifique possíveis obstáculos que
possam comprometer a regularidade.

Apresente formas equilibradas de lidar
com essas situações.

6. RECOMENDAÇÕES PRÁTICAS

Elabore recomendações claras e aplicáveis.

Evite recomendações genéricas.

Cada recomendação deve estar relacionada
a uma necessidade identificada nos dados.


==================================================
REGRAS OBRIGATÓRIAS
==================================================

- Não some novamente as horas.
- Não realize cálculos matemáticos.
- Não altere os valores fornecidos pelo Django.
- Não invente resultados.
- Não estabeleça metas oficiais.
- Não imponha uma quantidade de horas
  sem que ela tenha sido fornecida.
- Não confunda ano civil com ano de serviço.
- Não produza uma agenda mensal detalhada.
  Essa será a responsabilidade do
  Annual Schedule Agent.

Os valores de horas estarão em HH:MM.

Preserve os valores apresentados nos dados.


==================================================
FORMATO DE RESPOSTA
==================================================

Retorne exclusivamente um JSON válido,
sem markdown ou explicações externas.

Utilize exatamente esta estrutura:

{{
    "agent": "Annual Planning Strategist",

    "status": "SUCCESS",

    "main_strategy": "Estratégia principal para o ano de serviço.",

    "strategic_objectives": [

        {{
            "objective": "Objetivo estratégico.",
            "description": "Descrição do objetivo.",
            "priority": "HIGH"
        }}

    ],

    "organization_recommendations": [

        {{
            "area": "Organização do tempo",
            "recommendation": "Recomendação prática.",
            "expected_benefit": "Benefício esperado."
        }}

    ],

    "potential_challenges": [

        {{
            "challenge": "Possível dificuldade.",
            "mitigation": "Forma equilibrada de lidar."
        }}

    ],

    "final_recommendation": "Orientação estratégica final."
}}

"""

        response = client.models.generate_content(

            model=model,

            contents=prompt,

            config=types.GenerateContentConfig(

                temperature=0.4,

                response_mime_type="application/json"

            )

        )

        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError(
                "A resposta do Gemini não possui o formato esperado."
            )

        logger.info(
            "Annual Planning Strategist executado com sucesso."
        )

        return result

    except Exception as error:

        logger.exception(
            "Erro ao executar Annual Planning Strategist: %s",
            error
        )

        return {

            "agent": "Annual Planning Strategist",

            "status": "ERROR",

            "main_strategy": (
                "Não foi possível desenvolver "
                "a estratégia anual."
            ),

            "strategic_objectives": [],

            "organization_recommendations": [],

            "potential_challenges": [],

            "final_recommendation": (
                "A estratégia precisa ser "
                "gerada novamente."
            )

        }
