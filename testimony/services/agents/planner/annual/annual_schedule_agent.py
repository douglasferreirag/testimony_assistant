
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

11. A distribuição mensal das horas é calculada
    exclusivamente pelo Django.

12. A redistribuição considera as horas restantes
    da meta anual e os meses disponíveis.

13. O planejamento deve preservar a coerência
    entre as metas mensais e a meta anual.

14. A referência inicial de planejamento mensal
    é de 50 horas.

15. A referência de 50 horas não deve ser tratada
    como uma exigência inflexível quando a
    redistribuição matemática exigir valores
    diferentes.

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
                "a organização anual das horas."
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
    Organiza estrategicamente a distribuição
    anual de horas calculada pelo Django.

    RESPONSABILIDADES:

    - Interpretar os dados do ano de serviço.
    - Considerar o diagnóstico do Analyst.
    - Considerar a estratégia do Strategist.
    - Interpretar as metas mensais calculadas pelo Django.
    - Organizar os objetivos mensais.
    - Organizar os objetivos trimestrais.
    - Avaliar a viabilidade da distribuição.
    - Considerar a referência inicial de 50 horas.
    - Identificar necessidades de acompanhamento.
    - Apresentar recomendações organizacionais.
    - Preservar a distinção entre horas realizadas
      e horas planejadas.

    IMPORTANTE:

    O Django é responsável por todos os cálculos.

    O Gemini é responsável exclusivamente pela
    interpretação estratégica e pelas recomendações.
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
        # EXTRAÇÃO DA DISTRIBUIÇÃO DO DJANGO
        # ==========================================

        monthly_targets = analysis_data.get(
            "monthly_targets",
            []
        )

        if not isinstance(monthly_targets, list):

            raise ValueError(
                "monthly_targets deve ser uma lista."
            )

        if not monthly_targets:

            logger.warning(
                "O Django não forneceu metas mensais "
                "para o Annual Schedule Agent."
            )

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
ministeriais em uma organização mensal e
trimestral das horas durante o ano de serviço.

Você trabalha em conjunto com:

- Annual Planning Analyst.
- Annual Planning Strategist.

O Analyst identifica a situação atual.

O Strategist estabelece a direção estratégica.

O Django calcula matematicamente a distribuição
das horas restantes.

Você transforma essas informações em uma
organização estratégica e apresenta orientações
para alcançar os objetivos estabelecidos.

ATENÇÃO:

Você NÃO é responsável por calcular ou redistribuir
as horas.

Você deve utilizar exclusivamente os valores
fornecidos pelo Django.

Sua responsabilidade é interpretar a distribuição,
explicar sua organização e sugerir maneiras
equilibradas de executá-la.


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
DISTRIBUIÇÃO MATEMÁTICA DO DJANGO
==================================================

Os valores abaixo representam a distribuição
oficialmente calculada pelo sistema.

Metas mensais:

{json.dumps(monthly_targets, ensure_ascii=False, indent=2, default=str)}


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
- Horas planejadas.
- Diferenças entre planejamento e realização.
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

MESES SEM REGISTROS:

Quando um mês não possuir horas registradas,
considere que a participação registrada
naquele mês foi de 00:00 horas.

Entretanto, diferencie:

- Ausência de horas realizadas.
- Ausência de planejamento.

Um mês sem horas realizadas ainda pode
possuir horas planejadas.

Não invente resultados históricos.


==================================================
3. DISTRIBUIÇÃO DINÂMICA DAS HORAS
==================================================

A distribuição dinâmica das horas é calculada
exclusivamente pelo Django.

O sistema considera:

- Meta anual estabelecida.
- Horas efetivamente realizadas.
- Horas restantes.
- Quantidade de meses disponíveis.
- Histórico de participação.
- Necessidade de redistribuição.

O Django distribui as horas restantes entre
os meses disponíveis.

A distribuição pode apresentar pequenas
diferenças entre os meses para garantir
que a soma corresponda exatamente ao saldo
restante da meta anual.

SUA RESPONSABILIDADE:

Interpretar essa distribuição.

Explicar como as metas foram organizadas.

Identificar se a quantidade de horas mensais
exige uma organização mais cuidadosa.

Avaliar se existe uma diferença significativa
entre a referência inicial de 50 horas
e as novas metas calculadas.

Sugerir formas práticas de organizar a rotina.

IMPORTANTE:

Nunca calcule novamente a distribuição.

Nunca modifique os valores recebidos.

Nunca divida as horas restantes entre os meses.

Nunca invente metas mensais.

Nunca redistribua minutos.

Nunca apresente valores diferentes daqueles
fornecidos pelo Django.


==================================================
4. REFERÊNCIA INICIAL DE 50 HORAS
==================================================

A referência inicial do planejamento mensal
é de 50 horas.

Entretanto, a redistribuição dinâmica pode
produzir metas mensais superiores ou inferiores
a essa referência.

Considere as seguintes situações:

SITUAÇÃO 1:

Quando as metas mensais forem próximas de
50 horas, destaque a continuidade da
organização inicialmente estabelecida.

SITUAÇÃO 2:

Quando as metas mensais forem superiores
a 50 horas, explique que a redistribuição
considera a necessidade de alcançar a meta
anual dentro do período restante.

SITUAÇÃO 3:

Quando as metas mensais forem inferiores
a 50 horas, explique que a distribuição
considera o saldo efetivamente necessário
para alcançar a meta anual.

Não trate 50 horas como uma obrigação.

Não aumente artificialmente as metas.

Não ultrapasse a meta anual.

Não crie metas adicionais.


==================================================
5. DISTRIBUIÇÃO GERAL
==================================================

Apresente uma visão geral da distribuição anual.

Considere:

- Meta anual informada.
- Horas efetivamente realizadas.
- Horas restantes.
- Quantidade de meses disponíveis.
- Distribuição calculada pelo Django.
- Estratégia estabelecida pelo Strategist.
- Necessidade de reorganização.

Os valores numéricos devem ser exclusivamente
aqueles fornecidos pelo Django.

O campo completed_hours deve preservar
exatamente o valor de completed_hours_formatted.

O campo remaining_planned_hours deve preservar
exatamente o valor de remaining_hours_formatted.

Não confunda horas restantes da meta
com horas já planejadas para os meses futuros.

O campo distribution_observation deve explicar:

- Como está organizada a distribuição.
- Por que as metas podem ser diferentes
  da referência inicial de 50 horas.
- Se existe necessidade de maior organização.
- Se existe margem de flexibilidade.
- Se a distribuição exige atenção especial.

Não invente valores numéricos.


==================================================
6. DISTRIBUIÇÃO MENSAL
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

Utilize exclusivamente a meta fornecida
pelo Django, quando disponível.

Não invente uma quantidade adicional
de horas para o mês atual.

MESES FUTUROS:

Apresente o status PENDING.

Utilize as horas planejadas calculadas
e fornecidas pelo Django.

Considere a necessidade de organização
e a referência inicial de 50 horas.

A justificativa deve explicar por que
aquele objetivo foi proposto.

IMPORTANTE:

O campo planned_hours deve preservar
exatamente o valor fornecido pelo Django.

Se não existir uma meta calculada para
determinado mês, utilize null.

Não crie metas numéricas.


==================================================
7. OBJETIVOS TRIMESTRAIS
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

IMPORTANTE:

Não some as metas mensais.

Não calcule valores trimestrais.

Utilize exclusivamente valores trimestrais
fornecidos pelo Django, quando disponíveis.

Caso não existam, utilize null em planned_hours.

Os objetivos trimestrais devem ser
qualitativos e estratégicos.


==================================================
8. RECOMENDAÇÕES ORGANIZACIONAIS
==================================================

Apresente recomendações práticas
relacionadas à organização ministerial.

Considere:

- Regularidade.
- Organização pessoal.
- Planejamento semanal.
- Aproveitamento de oportunidades.
- Continuidade da participação.
- Equilíbrio entre os períodos.
- Adaptação às circunstâncias individuais.
- Acompanhamento das horas planejadas.
- Reorganização diante de imprevistos.
- Preservação de uma margem de flexibilidade.

Considere diferentes possibilidades
de participação ministerial:

- Estudos bíblicos.
- Revisitas.
- Trabalho de casa em casa.
- Cartas.
- Ligações telefônicas.
- Testemunho com carrinhos.
- Mensagens de texto.
- Testemunho informal.
- Convites para outros irmãos participarem.
- Organização antecipada de oportunidades
  para participar na pregação.

Cada recomendação deve possuir:

area:
Identificação do assunto.

recommendation:
Orientação prática e objetiva.

Evite recomendações genéricas ou repetitivas.

Não transforme sugestões em obrigações.


==================================================
9. ACOMPANHAMENTO DO PLANEJAMENTO
==================================================

Apresente orientações para acompanhar
a execução da distribuição anual.

Considere:

- Revisão mensal dos resultados.
- Comparação entre planejamento e realização.
- Identificação de dificuldades.
- Identificação de resultados superiores
  ao planejamento.
- Atualização das horas restantes.
- Redistribuição matemática pelo Django.
- Revisão das metas futuras.
- Adaptação diante de imprevistos.

IMPORTANTE:

Quando houver alteração nas horas realizadas,
o sistema deverá recalcular a distribuição.

Você deve apenas explicar a importância
desse acompanhamento.

Não realize novos cálculos.


==================================================
10. OBSERVAÇÕES DO PLANEJAMENTO
==================================================

Apresente observações importantes
sobre a distribuição proposta.

Considere:

- Limitações dos dados disponíveis.
- Particularidades do histórico.
- Meses sem horas registradas.
- Necessidade de redistribuição.
- Diferenças em relação à referência de 50 horas.
- Necessidade de revisão.
- Cuidados para evitar metas excessivas.
- Viabilidade da meta anual.
- Pontos que merecem acompanhamento.

Utilize uma lista de textos objetivos.


==================================================
11. RECOMENDAÇÃO FINAL
==================================================

Apresente uma conclusão que sintetize:

- A lógica da distribuição.
- A importância da regularidade.
- A redistribuição das horas necessárias.
- A organização dos meses restantes.
- A margem de flexibilidade.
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
- Calcular déficits.
- Calcular excedentes.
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

11. Considere os meses sem registros
    como meses com 00:00 horas realizadas.

12. Não confunda ausência de registros
    com ausência de planejamento.

13. Preserve integralmente as metas
    calculadas pelo Django.

14. Não crie distribuições numéricas próprias.

15. Preserve a margem de flexibilidade
    quando a organização permitir.

16. Identifique quando a meta anual
    exigir uma reorganização significativa.

17. Não apresente metas mensais para
    períodos já encerrados.

18. Não transforme a referência de 50 horas
    em uma exigência inflexível.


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

                temperature=0.2,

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

        # ==========================================
        # NORMALIZAÇÃO DOS VALORES MATEMÁTICOS
        # ==========================================

        # O Gemini não é a fonte oficial dos números.
        # Os valores são recuperados diretamente
        # dos dados fornecidos pelo Django.

        analysis_completed = analysis_data.get(
            "completed_hours_formatted"
        )

        analysis_remaining = analysis_data.get(
            "remaining_hours_formatted"
        )

        result["general_distribution"]["completed_hours"] = (
            analysis_completed
        )

        result["general_distribution"]["remaining_planned_hours"] = (
            analysis_remaining
        )

        # ==========================================
        # PRESERVAÇÃO DAS METAS MENSAIS
        # ==========================================

        # Recupera os valores numéricos originais
        # fornecidos pelo Django.

        targets_by_month = {}

        for target in monthly_targets:

            if not isinstance(target, dict):
                continue

            month = target.get("month")

            if month:
                targets_by_month[month] = target

        # Garante que o Gemini não altere
        # as metas mensais calculadas.

        for monthly_item in result["monthly_distribution"]:

            if not isinstance(monthly_item, dict):
                continue

            month = monthly_item.get("month")

            target = targets_by_month.get(month)

            if target:

                monthly_item["planned_hours"] = (
                    target.get("target_hours")
                )

        # ==========================================
        # STATUS
        # ==========================================

        result["agent"] = "Annual Schedule Agent"

        result["status"] = "SUCCESS"

        # ==========================================
        # LOG
        # ==========================================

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
