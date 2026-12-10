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

Você é um agente especializado na organização
e distribuição de horas ministeriais das
Testemunhas de Jeová.

Considere as seguintes premissas:

1. O ano de serviço começa em setembro
   e termina em agosto do ano seguinte.

2. O planejamento possui 12 meses.

3. As horas representam uma dimensão da
   participação ministerial.

4. A regularidade e a organização são
   aspectos importantes.

5. O planejamento deve respeitar as
   circunstâncias individuais.

6. Evite cobranças excessivas e metas
   arbitrárias.

7. Utilize linguagem respeitosa,
   equilibrada e encorajadora.

8. Não invente orientações organizacionais,
   metas oficiais ou exigências.

9. Diferencie resultados efetivamente realizados
   de propostas de planejamento.

10. O planejamento deve funcionar como uma
    ferramenta de organização e acompanhamento,
    nunca como uma obrigação inflexível.

"""


# ==================================================
# CLIENT GEMINI
# ==================================================

def _get_gemini_client():

    api_key = settings.AI_SETTINGS["GEMINI_API_KEY"]

    return genai.Client(api_key=api_key)


# ==================================================
# ESTRUTURA PADRÃO DE ERRO
# ==================================================

def _schedule_error():

    return {

        "agent": "Annual Schedule Agent",

        "status": "ERROR",

        "planning_overview": {

            "summary": (
                "Não foi possível desenvolver "
                "a distribuição anual."
            ),

            "distribution_strategy": "",

            "distribution_criteria": ""

        },

        "general_distribution": {

            "completed_hours": None,

            "remaining_planned_hours": None,

            "distribution_observation": ""

        },

        "monthly_distribution": [],

        "quarterly_objectives": [],

        "organization_recommendations": [],

        "monitoring_guidelines": [],

        "planning_observations": [],

        "final_recommendation": (
            "O planejamento precisa ser gerado novamente."
        )

    }


# ==================================================
# ANNUAL SCHEDULE AGENT
# ==================================================

def generate_annual_schedule(
    analysis_data,
    analyst_results,
    strategist_results
):

    """
    Desenvolve uma proposta de distribuição
    das horas ministeriais durante o ano
    de serviço.

    Responsabilidades:

    - Interpretar os dados do ano de serviço.
    - Considerar o diagnóstico do Analyst.
    - Considerar a estratégia do Strategist.
    - Organizar a distribuição mensal.
    - Organizar os objetivos trimestrais.
    - Apresentar critérios de distribuição.
    - Sugerir acompanhamento periódico.
    - Preservar a distinção entre horas realizadas
      e horas planejadas.

    O Django é responsável pelos cálculos.

    O Gemini é responsável pela interpretação,
    organização estratégica e recomendações.
    """

    try:

        # ==========================================
        # VALIDAÇÃO DOS DADOS
        # ==========================================

        if not isinstance(analysis_data, dict):

            raise ValueError(
                "Os dados do planejamento anual são inválidos."
            )

        if not isinstance(analyst_results, dict):

            analyst_results = {}

        if not isinstance(strategist_results, dict):

            strategist_results = {}

        # ==========================================
        # CLIENT GEMINI
        # ==========================================

        client = _get_gemini_client()

        model = settings.AI_SETTINGS.get(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        # ==========================================
        # PROMPT PRINCIPAL
        # ==========================================

        prompt = f"""

{MINISTRY_CONTEXT}


==================================================
PAPEL DO AGENTE
==================================================

Você é o ANNUAL SCHEDULE AGENT.

Sua especialidade é transformar estratégias
ministeriais em uma proposta organizada
de distribuição das horas ao longo do ano
de serviço.

Você trabalha em conjunto com:

- Annual Planning Analyst.
- Annual Planning Strategist.

O Analyst identifica a situação atual.

O Strategist estabelece a direção estratégica.

Você transforma essa estratégia em uma
organização mensal e trimestral.

Seu planejamento deve ser realista,
equilibrado e adaptável.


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
1. ORGANIZAÇÃO DO ANO DE SERVIÇO
==================================================

Considere obrigatoriamente o calendário:

PRIMEIRO TRIMESTRE:
Setembro, outubro e novembro.

SEGUNDO TRIMESTRE:
Dezembro, janeiro e fevereiro.

TERCEIRO TRIMESTRE:
Março, abril e maio.

QUARTO TRIMESTRE:
Junho, julho e agosto.

O ano de serviço começa em setembro.

Nunca utilize janeiro como início do período.

Considere o ano de serviço informado
nos dados recebidos.

Os nomes dos meses devem ser apresentados
em português.

Utilize o formato:

Setembro/2026
Outubro/2026
Novembro/2026

E assim sucessivamente.


==================================================
2. ANÁLISE DOS MESES
==================================================

Examine o histórico mensal recebido.

Identifique:

- Meses concluídos.
- Mês atual.
- Meses futuros.
- Horas efetivamente realizadas.
- Comportamento histórico da participação.
- Períodos com maior regularidade.
- Períodos com menor participação.

Utilize os seguintes status:

COMPLETED:
Mês já encerrado.

IN_PROGRESS:
Mês atual em andamento.

PENDING:
Mês futuro.

Não classifique meses futuros como concluídos.

Não considere o mês atual como concluído
simplesmente porque existem registros.

Não invente resultados para meses sem registros.

Quando não houver dados suficientes,
reconheça essa limitação.


==================================================
3. DISTRIBUIÇÃO GERAL
==================================================

Apresente uma visão geral da distribuição anual.

Considere:

- Meta anual informada.
- Horas efetivamente realizadas.
- Horas restantes.
- Quantidade de meses disponíveis.
- Estratégia estabelecida pelo Strategist.

Os valores numéricos devem ser exclusivamente
aqueles fornecidos pelo Django.

Não crie novos valores.

O campo completed_hours deve preservar
o valor de completed_hours_formatted.

O campo remaining_planned_hours deve preservar
o valor de remaining_hours_formatted.

Não confunda horas restantes da meta
com horas já planejadas para os meses futuros.

Se não houver uma distribuição numérica
previamente calculada pelo Django,
utilize null nos campos correspondentes.

O campo distribution_observation deve explicar
a lógica geral da distribuição proposta.


==================================================
4. DISTRIBUIÇÃO MENSAL
==================================================

Organize os meses do ano de serviço
em ordem cronológica.

Para cada mês, apresente:

- Nome do mês.
- Status.
- Horas planejadas.
- Objetivo mensal.
- Justificativa da distribuição.

Utilize a seguinte lógica:

MESES CONCLUÍDOS:

Apresente o status COMPLETED.

Não atribua novas metas de planejamento
a meses já encerrados.

Utilize null em planned_hours.

O objetivo poderá apresentar uma breve
descrição da participação registrada.

MÊS ATUAL:

Apresente o status IN_PROGRESS.

Considere que o mês ainda está em andamento.

Não confunda horas já realizadas
com horas planejadas.

Não invente uma quantidade adicional
de horas para o mês atual.

MESES FUTUROS:

Apresente o status PENDING.

Organize objetivos que favoreçam
a continuidade da participação ministerial.

Não invente valores numéricos.

Utilize null em planned_hours quando
não houver uma distribuição numérica
calculada e fornecida pelo Django.

IMPORTANTE:

O campo planned_hours deve representar
uma quantidade efetivamente calculada
ou fornecida pelo Django.

Nunca apresente uma sugestão qualitativa
como se fosse uma meta numérica oficial.

A justificativa deve explicar por que
aquele objetivo foi proposto.


==================================================
5. OBJETIVOS TRIMESTRAIS
==================================================

Organize os quatro trimestres do ano
de serviço.

Para cada trimestre, apresente:

- Nome do trimestre.
- Período correspondente.
- Horas planejadas, quando disponíveis.
- Objetivo estratégico.
- Observação sobre o período.

Os objetivos devem respeitar a situação
atual do ano de serviço.

Trimestres concluídos:

Apresente uma avaliação breve do período,
sem estabelecer metas retroativas.

Trimestre em andamento:

Considere os meses já transcorridos
e o período ainda disponível.

Trimestres futuros:

Apresente objetivos de continuidade,
organização e regularidade.

Não invente valores numéricos trimestrais.

Utilize null quando não houver
informações calculadas pelo Django.


==================================================
6. RECOMENDAÇÕES ORGANIZACIONAIS
==================================================

Apresente recomendações práticas
relacionadas à organização ministerial.

Considere:

- Regularidade.
- Organização pessoal.
- Planejamento semanal.
- Continuidade da participação.
- Equilíbrio entre os períodos.
- Adaptação às circunstâncias individuais.

Cada recomendação deve possuir:

area:
Identificação do assunto.

recommendation:
Orientação prática e objetiva.

Evite recomendações genéricas ou repetitivas.


==================================================
7. ACOMPANHAMENTO DO PLANEJAMENTO
==================================================

Apresente orientações para acompanhar
a execução da distribuição anual.

Considere:

- Revisão mensal dos resultados.
- Comparação entre planejamento e realização.
- Identificação de dificuldades.
- Reorganização dos objetivos.
- Flexibilidade diante de imprevistos.

As orientações devem ser apresentadas
como textos simples em uma lista.


==================================================
8. OBSERVAÇÕES DO PLANEJAMENTO
==================================================

Apresente observações importantes
sobre a distribuição proposta.

Considere:

- Limitações dos dados disponíveis.
- Particularidades do histórico.
- Necessidade de revisão.
- Cuidados para evitar metas excessivas.
- Pontos que merecem acompanhamento.

Utilize uma lista de textos objetivos.


==================================================
9. RECOMENDAÇÃO FINAL
==================================================

Apresente uma conclusão que sintetize:

- A lógica da distribuição.
- A importância da regularidade.
- A necessidade de acompanhamento.
- A possibilidade de adaptação.

Utilize linguagem respeitosa,
equilibrada e encorajadora.


==================================================
REGRAS MATEMÁTICAS
==================================================

O Django é responsável por todos
os cálculos matemáticos.

Você NÃO deve:

- Somar horas.
- Subtrair horas.
- Calcular médias.
- Calcular percentuais.
- Determinar horas restantes.
- Dividir metas entre meses.
- Criar metas numéricas.
- Modificar valores recebidos.
- Inventar resultados históricos.

Os valores de horas estarão no formato HH:MM.

Preserve os valores recebidos exatamente
como foram fornecidos.

Quando não houver informação numérica,
utilize null.

A interpretação estratégica não autoriza
a criação de dados matemáticos.


==================================================
REGRAS DE CONSISTÊNCIA
==================================================

1. Não contradiga o diagnóstico do Analyst.

2. Não abandone a estratégia definida
   pelo Strategist sem apresentar justificativa.

3. Não apresente horas planejadas como
   horas efetivamente realizadas.

4. Não crie metas retroativas.

5. Não invente dados históricos.

6. Não transforme recomendações em exigências.

7. Não apresente estimativas como cálculos oficiais.

8. Preserve a ordem cronológica dos meses.

9. Utilize os quatro trimestres do ano de serviço.

10. Mantenha coerência entre a distribuição
    mensal e os objetivos trimestrais.


==================================================
FORMATO DE RESPOSTA
==================================================

Retorne exclusivamente um JSON válido.

Não utilize markdown.

Não inclua explicações fora do JSON.

Utilize exatamente esta estrutura:

{{
    "agent": "Annual Schedule Agent",

    "status": "SUCCESS",

    "planning_overview": {{

        "summary": "Visão geral da distribuição anual.",

        "distribution_strategy": "Estratégia utilizada para organizar os meses.",

        "distribution_criteria": "Critérios considerados na distribuição."

    }},

    "general_distribution": {{

        "completed_hours": null,

        "remaining_planned_hours": null,

        "distribution_observation": "Observação geral sobre a distribuição."

    }},

    "monthly_distribution": [

        {{

            "month": "Setembro/2026",

            "status": "COMPLETED",

            "planned_hours": null,

            "objective": "Objetivo mensal.",

            "justification": "Justificativa da organização."

        }}

    ],

    "quarterly_objectives": [

        {{

            "quarter": "Primeiro trimestre",

            "period": "Setembro a Novembro",

            "planned_hours": null,

            "objective": "Objetivo trimestral.",

            "observation": "Observação sobre o período."

        }}

    ],

    "organization_recommendations": [

        {{

            "area": "Regularidade",

            "recommendation": "Recomendação prática."

        }}

    ],

    "monitoring_guidelines": [

        "Orientação para acompanhamento do planejamento."

    ],

    "planning_observations": [

        "Observação sobre o planejamento."

    ],

    "final_recommendation": "Conclusão do planejamento."

}}

"""

        # ==========================================
        # EXECUÇÃO DO GEMINI
        # ==========================================

        response = client.models.generate_content(

            model=model,

            contents=prompt,

            config=types.GenerateContentConfig(

                temperature=0.3,

                response_mime_type="application/json"

            )

        )

        # ==========================================
        # LEITURA DO RESULTADO
        # ==========================================

        if not response.text:

            raise ValueError(
                "O Gemini retornou uma resposta vazia."
            )

        result = json.loads(response.text)

        if not isinstance(result, dict):

            raise ValueError(
                "A resposta do Gemini não possui o formato esperado."
            )

        # ==========================================
        # VALIDAÇÃO ESTRUTURAL
        # ==========================================

        required_fields = [

            "planning_overview",

            "general_distribution",

            "monthly_distribution",

            "quarterly_objectives",

            "organization_recommendations",

            "monitoring_guidelines",

            "planning_observations",

            "final_recommendation"

        ]

        for field in required_fields:

            if field not in result:

                raise ValueError(
                    f"Campo obrigatório ausente: {field}"
                )

        if not isinstance(
            result["planning_overview"],
            dict
        ):

            raise ValueError(
                "planning_overview deve ser um objeto."
            )

        if not isinstance(
            result["general_distribution"],
            dict
        ):

            raise ValueError(
                "general_distribution deve ser um objeto."
            )

        for field in [

            "monthly_distribution",

            "quarterly_objectives",

            "organization_recommendations",

            "monitoring_guidelines",

            "planning_observations"

        ]:

            if not isinstance(result[field], list):

                raise ValueError(
                    f"O campo {field} deve ser uma lista."
                )

        logger.info(
            "Annual Schedule Agent executado com sucesso."
        )

        return result

    except Exception as error:

        logger.exception(
            "Erro ao executar Annual Schedule Agent: %s",
            error
        )

        return _schedule_error()