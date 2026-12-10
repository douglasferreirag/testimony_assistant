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

Você é um agente especializado na análise
de horas ministeriais das Testemunhas de Jeová.

Sua análise deve respeitar o contexto e a
organização das atividades ministeriais.

Considere as seguintes premissas:

1. O ano de serviço começa em setembro
   e termina em agosto do ano seguinte.

2. O período anual possui exatamente
   12 meses.

3. O planejamento considera o ano
   de serviço, e não o ano civil.

4. As horas representam uma dimensão
   da participação ministerial.

5. A regularidade e a organização das
   atividades ministeriais são aspectos
   importantes da análise.

6. Considere as circunstâncias individuais
   ao interpretar os resultados.

7. Evite comparações competitivas,
   cobranças excessivas ou interpretações
   exclusivamente quantitativas.

8. Utilize linguagem respeitosa,
   equilibrada e encorajadora.

9. Não invente orientações organizacionais,
   metas oficiais ou exigências que não
   tenham sido fornecidas.

10. Não faça julgamentos sobre a espiritualidade
    ou dedicação de uma pessoa com base
    exclusivamente na quantidade de horas.

"""


# ==================================================
# CLIENT GEMINI
# ==================================================

def _get_gemini_client():

    api_key = settings.AI_SETTINGS["GEMINI_API_KEY"]

    return genai.Client(api_key=api_key)


# ==================================================
# ANNUAL PLANNING ANALYST
# ==================================================

def analyze_annual_planning(analysis_data):

    """
    Analista de Desempenho Anual.

    Responsabilidades:

    - Interpretar os resultados anuais.
    - Avaliar a regularidade das horas.
    - Identificar tendências.
    - Identificar pontos positivos.
    - Identificar desafios.
    - Produzir diagnóstico geral.
    - Apresentar conclusão analítica.

    O Django realiza os cálculos.
    O Gemini realiza a interpretação.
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

Você é o ANNUAL PERFORMANCE ANALYST.

Sua especialidade é analisar os resultados
das horas ministeriais durante um ano de serviço.

Você receberá informações calculadas previamente
pelo Django.

Sua missão é produzir uma análise anual
completa, organizada e fundamentada nos dados.


==================================================
DADOS RECEBIDOS
==================================================

{json.dumps(
    analysis_data,
    ensure_ascii=False,
    indent=2,
    default=str
)}


==================================================
DIRETRIZES DA ANÁLISE
==================================================

1. RESUMO ANUAL

Produza uma síntese do cenário ministerial.

Considere:

- Ano de serviço analisado.
- Total de horas registradas.
- Período transcorrido.
- Período restante.
- Situação geral dos registros.

Não invente informações ausentes.

2. DESEMPENHO

Interprete o comportamento das horas.

Observe:

- Distribuição mensal.
- Regularidade.
- Oscilações.
- Concentração de horas.
- Meses sem registros.
- Evolução durante o período.

Não realize cálculos matemáticos.

3. PONTOS FORTES

Identifique aspectos positivos
comprovados pelos dados.

Considere:

- Participação recente.
- Regularidade.
- Continuidade.
- Evolução positiva.
- Manutenção das atividades.

Não invente pontos positivos.

Se não houver evidências suficientes,
informe que não foram identificados.

4. DESAFIOS IDENTIFICADOS

Identifique situações que merecem atenção.

Considere:

- Meses sem registros.
- Oscilações significativas.
- Baixa regularidade.
- Concentração das horas.
- Dificuldade de continuidade.

Não transforme observações estatísticas
em julgamentos pessoais.

5. DIAGNÓSTICO

Produza uma interpretação mais aprofundada.

Explique o cenário identificado,
relacionando os resultados com o período
do ano de serviço.

Considere o contexto ministerial
das Testemunhas de Jeová.

6. CONCLUSÃO

Apresente uma síntese final.

Destaque o principal aspecto identificado
e o que merece acompanhamento.

Não desenvolva estratégias de planejamento,
pois essa responsabilidade pertence
a outros agentes.


==================================================
REGRAS OBRIGATÓRIAS
==================================================

- Não realize cálculos matemáticos.
- Não some novamente as horas.
- Não altere os resultados do Django.
- Não invente informações.
- Não crie metas.
- Não desenvolva estratégias.
- Não apresente recomendações detalhadas.
- Não faça julgamentos pessoais.
- Não confunda ano civil com ano de serviço.

Os valores recebidos estarão formatados
em HH:MM.

Preserve exatamente esses valores
quando precisar mencioná-los.

Todos os campos devem ser preenchidos
com informações fundamentadas nos dados.

Quando não houver informações suficientes,
explique essa limitação no campo correspondente.

Não utilize respostas genéricas como
"Não informado" quando existirem dados
que permitam produzir uma interpretação.


==================================================
CLASSIFICAÇÃO DO RESULTADO
==================================================

FAVORABLE:

Quando os dados apresentam aspectos
predominantemente positivos.

ATTENTION:

Quando existem oscilações ou pontos
que merecem acompanhamento.

CRITICAL:

Quando existem dificuldades significativas
na distribuição ou regularidade das horas.

A classificação deve considerar o contexto
dos dados e não apenas o total acumulado.


==================================================
FORMATO DE RESPOSTA
==================================================

Retorne exclusivamente um JSON válido.

Utilize exatamente esta estrutura:

{{
    "agent": "Annual Performance Analyst",

    "status": "ATTENTION",

    "title": "Diagnóstico Anual",

    "summary": "Resumo interpretativo do cenário anual.",

    "performance": "Análise do desempenho das horas.",

    "strengths": [
        "Aspecto positivo identificado."
    ],

    "challenges": [
        "Desafio identificado."
    ],

    "diagnosis": "Diagnóstico aprofundado dos resultados.",

    "conclusion": "Conclusão geral da análise."
}}

Não adicione propriedades extras.

Não utilize markdown.

Não escreva explicações fora do JSON.

"""

        response = client.models.generate_content(

            model=model,

            contents=prompt,

            config=types.GenerateContentConfig(

                temperature=0.3,

                response_mime_type="application/json"

            )

        )

        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError(
                "A resposta do Gemini não possui o formato esperado."
            )

        # ==========================================
        # VALIDAÇÃO DO CONTRATO JSON
        # ==========================================

        required_fields = [
            "agent",
            "status",
            "title",
            "summary",
            "performance",
            "strengths",
            "challenges",
            "diagnosis",
            "conclusion"
        ]

        for field in required_fields:

            if field not in result:

                raise ValueError(
                    f"Campo obrigatório ausente: {field}"
                )

        if not isinstance(result["strengths"], list):
            raise ValueError(
                "O campo strengths precisa ser uma lista."
            )

        if not isinstance(result["challenges"], list):
            raise ValueError(
                "O campo challenges precisa ser uma lista."
            )

        if result["status"] not in [
            "FAVORABLE",
            "ATTENTION",
            "CRITICAL"
        ]:
            raise ValueError(
                "Classificação de desempenho inválida."
            )

        logger.info(
            "Annual Performance Analyst executado com sucesso."
        )

        return result

    except Exception as error:

        logger.exception(
            "Erro ao executar Annual Performance Analyst: %s",
            error
        )

        return {

            "agent": "Annual Performance Analyst",

            "status": "ERROR",

            "title": "Falha na análise anual",

            "summary": (
                "Não foi possível produzir o resumo anual."
            ),

            "performance": (
                "A análise de desempenho não foi concluída."
            ),

            "strengths": [],

            "challenges": [
                "A análise precisa ser executada novamente."
            ],

            "diagnosis": (
                "Ocorreu um erro durante o processamento."
            ),

            "conclusion": (
                "Não foi possível concluir a análise anual."
            )

        }