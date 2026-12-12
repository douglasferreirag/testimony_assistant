
import json
import logging

from typing import Any

from django.conf import settings

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


# ==================================================
# CONSTANTES
# ==================================================

AGENT_NAME = "Annual Performance Analyst"

DEFAULT_MODEL = "gemini-2.5-flash"

VALID_STATUSES = {
    "FAVORABLE",
    "ATTENTION",
    "CRITICAL",
}

REQUIRED_FIELDS = {
    "agent",
    "status",
    "title",
    "summary",
    "performance",
    "strengths",
    "challenges",
    "diagnosis",
    "conclusion",
}

TEXT_FIELDS = {
    "title",
    "summary",
    "performance",
    "diagnosis",
    "conclusion",
}

LIST_FIELDS = {
    "strengths",
    "challenges",
}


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

11. A referência de 50 horas mensais é um
    parâmetro de planejamento informado pelo
    sistema, não uma exigência organizacional.

12. Uma quantidade inferior a 50 horas não
    representa, por si só, falta de dedicação.

13. Uma quantidade superior a 50 horas pode
    representar um excedente em relação à
    referência de planejamento, mas não deve
    ser interpretada como obrigação de manter
    esse mesmo ritmo.

14. O planejamento deve considerar a
    flexibilidade e as circunstâncias
    individuais.

15. Diferencie participação ministerial,
    desempenho quantitativo e cumprimento
    de objetivos pessoais.

16. Não interprete ausência de registros
    automaticamente como ausência de
    participação ministerial.

17. Diferencie dados inexistentes,
    dados zerados e meses sem registros,
    conforme as informações fornecidas.

"""


# ==================================================
# CLIENT GEMINI
# ==================================================

def _get_gemini_client():

    """
    Inicializa o cliente oficial do Google Gemini.

    A chave de API é obtida exclusivamente
    das configurações protegidas do Django.
    """

    api_key = settings.AI_SETTINGS.get(
        "GEMINI_API_KEY"
    )

    if not api_key:

        raise ValueError(
            "GEMINI_API_KEY não configurada."
        )

    return genai.Client(
        api_key=api_key
    )


# ==================================================
# VALIDAÇÃO DOS DADOS DE ENTRADA
# ==================================================

def _validate_analysis_data(analysis_data: Any) -> dict:

    """
    Valida os dados recebidos da camada de serviço.

    O agente recebe dados previamente calculados
    pelo Django e não deve modificar seus valores.
    """

    if not isinstance(analysis_data, dict):

        raise ValueError(
            "Os dados de análise precisam ser um dicionário."
        )

    if not analysis_data:

        raise ValueError(
            "Os dados de análise não podem estar vazios."
        )

    try:

        json.dumps(
            analysis_data,
            ensure_ascii=False,
            default=str
        )

    except (TypeError, ValueError) as error:

        raise ValueError(
            "Os dados recebidos não podem ser serializados."
        ) from error

    return analysis_data


# ==================================================
# VALIDAÇÃO DA RESPOSTA DO GEMINI
# ==================================================

def _validate_agent_response(result: Any) -> dict:

    """
    Valida o contrato de resposta do agente.

    Garante que o JSON retornado pelo Gemini
    respeite a estrutura esperada pela aplicação.
    """

    if not isinstance(result, dict):

        raise ValueError(
            "A resposta do Gemini precisa ser um objeto JSON."
        )

    # ----------------------------------------------
    # CAMPOS OBRIGATÓRIOS
    # ----------------------------------------------

    missing_fields = REQUIRED_FIELDS - set(result.keys())

    if missing_fields:

        raise ValueError(
            "Campos obrigatórios ausentes: "
            + ", ".join(sorted(missing_fields))
        )

    # ----------------------------------------------
    # IDENTIFICAÇÃO DO AGENTE
    # ----------------------------------------------

    if result["agent"] != AGENT_NAME:

        raise ValueError(
            "Identificação do agente inválida."
        )

    # ----------------------------------------------
    # CLASSIFICAÇÃO DO RESULTADO
    # ----------------------------------------------

    if result["status"] not in VALID_STATUSES:

        raise ValueError(
            "Classificação de desempenho inválida."
        )

    # ----------------------------------------------
    # VALIDAÇÃO DOS CAMPOS TEXTUAIS
    # ----------------------------------------------

    for field in TEXT_FIELDS:

        value = result[field]

        if not isinstance(value, str):

            raise ValueError(
                f"O campo '{field}' precisa ser uma string."
            )

        if not value.strip():

            raise ValueError(
                f"O campo '{field}' não pode estar vazio."
            )

    # ----------------------------------------------
    # VALIDAÇÃO DAS LISTAS
    # ----------------------------------------------

    for field in LIST_FIELDS:

        value = result[field]

        if not isinstance(value, list):

            raise ValueError(
                f"O campo '{field}' precisa ser uma lista."
            )

        if not all(
            isinstance(item, str) and item.strip()
            for item in value
        ):

            raise ValueError(
                f"Todos os elementos de '{field}' "
                "precisam ser textos não vazios."
            )

    return result


# ==================================================
# PROMPT DO ANALISTA ANUAL
# ==================================================

def _build_annual_analysis_prompt(analysis_data: dict) -> str:

    """
    Constrói o prompt especializado do analista anual.

    O prompt estabelece os limites de atuação
    do agente e o contrato de saída esperado.
    """

    serialized_data = json.dumps(
        analysis_data,
        ensure_ascii=False,
        indent=2,
        default=str
    )

    return f"""

{MINISTRY_CONTEXT}


==================================================
IDENTIDADE DO AGENTE
==================================================

Você é o ANNUAL PERFORMANCE ANALYST.

Sua especialidade é interpretar o desempenho
das horas ministeriais durante um ano de serviço.

Você faz parte de uma arquitetura composta
por quatro agentes especializados:

1. Analyst: diagnóstico e interpretação.
2. Strategist: elaboração da estratégia.
3. Schedule: distribuição das horas.
4. Evaluator: avaliação do planejamento.

Sua responsabilidade é exclusivamente analítica.

Você não deve executar as responsabilidades
dos outros agentes.


==================================================
DADOS RECEBIDOS
==================================================

Os dados abaixo foram calculados previamente
pela aplicação Django.

{serialized_data}


==================================================
DIRETRIZES DA ANÁLISE
==================================================

1. RESUMO ANUAL

Produza uma síntese do cenário ministerial.

Considere:

- Ano de serviço analisado.
- Total de horas registradas.
- Meta anual estabelecida.
- Período transcorrido.
- Período restante.
- Saldo de horas.
- Situação geral dos registros.

Não invente informações ausentes.


2. DESEMPENHO GERAL

Interprete o comportamento das horas.

Observe:

- Distribuição mensal.
- Regularidade.
- Oscilações.
- Concentração de horas.
- Meses sem registros.
- Evolução durante o período.
- Relação entre desempenho realizado
  e meta anual.

Não realize cálculos matemáticos.


3. REFERÊNCIA MENSAL

O sistema poderá fornecer informações
sobre uma referência inicial de 50:00 horas
por mês.

Quando disponíveis, analise:

- Meses que atingiram a referência.
- Meses abaixo da referência.
- Meses acima da referência.
- Regularidade mensal.
- Evolução do desempenho.
- Comportamento dos ajustes mensais.

IMPORTANTE:

A referência de 50:00 horas é exclusivamente
um parâmetro de planejamento.

Não a apresente como exigência oficial.

Não interprete resultados inferiores
como falta de dedicação.

Não interprete resultados superiores
como obrigação de manter o mesmo ritmo.


4. DÉFICITS E EXCEDENTES

Quando o Django fornecer ajustes mensais,
interprete os resultados.

Considere:

- Déficits mensais.
- Excedentes mensais.
- Acúmulo de déficits.
- Acúmulo de excedentes.
- Alterações no saldo acumulado.
- Tendência de recuperação.
- Aumento do déficit.

Utilize exclusivamente os valores recebidos.

Não calcule diferenças.
Não some ajustes.
Não estime saldos.

Diferencie:

- Saldo negativo em relação à referência mensal.
- Saldo positivo em relação à referência mensal.
- Saldo da meta anual.

Esses indicadores possuem significados diferentes.


5. PONTOS FORTES

Identifique aspectos positivos comprovados
pelos dados.

Considere:

- Participação recente.
- Regularidade.
- Continuidade.
- Evolução positiva.
- Meses que atingiram ou ultrapassaram
  a referência mensal.
- Redução de déficits anteriores.
- Recuperação da regularidade.
- Manutenção das atividades.

Não invente pontos positivos.

Quando não houver evidências suficientes,
informe essa limitação.


6. DESAFIOS IDENTIFICADOS

Identifique situações que merecem atenção.

Considere:

- Meses sem registros.
- Oscilações significativas.
- Baixa regularidade.
- Concentração das horas.
- Déficits acumulados.
- Aumento das metas futuras.
- Dificuldade de continuidade.
- Distância entre desempenho atual
  e objetivo anual.

Não transforme observações estatísticas
em julgamentos pessoais.


7. DIAGNÓSTICO

Produza uma interpretação aprofundada.

Relacione:

- Desempenho anual.
- Histórico mensal.
- Referência de 50:00 horas.
- Déficits e excedentes.
- Saldo acumulado de ajustes.
- Tempo restante.
- Situação da meta anual.

Quando existirem dados adaptativos,
explique como o histórico influencia
a necessidade de reorganização futura.

Não estabeleça novas metas.

Não apresente distribuição mensal.

Não desenvolva estratégias.


8. CONCLUSÃO

Apresente uma síntese final.

Destaque:

- Principal aspecto do desempenho.
- Situação da regularidade mensal.
- Existência de déficits ou excedentes.
- Necessidade de acompanhamento.
- Aspectos que merecem atenção
  no restante do ano de serviço.

A conclusão deve ser equilibrada,
realista e encorajadora.


==================================================
CLASSIFICAÇÃO DO RESULTADO
==================================================

FAVORABLE:

Quando os dados apresentam aspectos
predominantemente positivos, com boa
regularidade ou evolução favorável.

ATTENTION:

Quando existem oscilações, déficits
ou pontos que merecem acompanhamento.

CRITICAL:

Quando existem dificuldades significativas
na distribuição ou regularidade das horas,
ou quando o cenário exige revisão cuidadosa.

A classificação deve considerar o contexto
completo dos dados.

Não classifique automaticamente um resultado
como CRITICAL apenas porque existem meses
abaixo de 50:00 horas.

Não utilize somente o total acumulado
para determinar a classificação.


==================================================
REGRAS DE ENGENHARIA E INTEGRIDADE
==================================================

- O Django é a fonte oficial dos cálculos.
- Não realize operações matemáticas.
- Não altere valores recebidos.
- Não invente informações.
- Não crie metas.
- Não desenvolva estratégias.
- Não apresente recomendações detalhadas.
- Não faça julgamentos pessoais.
- Não confunda ano civil com ano de serviço.
- Não confunda déficit mensal com déficit anual.
- Não confunda excedente mensal com cumprimento
  da meta anual.
- Preserve os valores em HH:MM.
- Não interprete ausência de registros
  como ausência de participação.
- Não transforme informações desconhecidas
  em afirmações factuais.

Todos os campos devem apresentar informações
fundamentadas nos dados recebidos.

Quando não houver informações suficientes,
explique a limitação no campo correspondente.

Evite respostas genéricas quando os dados
permitirem uma interpretação mais específica.


==================================================
CONTRATO DE RESPOSTA
==================================================

Retorne exclusivamente um JSON válido.

Utilize exatamente esta estrutura:

{{
    "agent": "Annual Performance Analyst",

    "status": "ATTENTION",

    "title": "Diagnóstico Anual",

    "summary": "Resumo interpretativo do cenário anual.",

    "performance": "Análise do desempenho anual e da regularidade mensal.",

    "strengths": [
        "Aspecto positivo identificado."
    ],

    "challenges": [
        "Desafio identificado."
    ],

    "diagnosis": "Diagnóstico aprofundado dos resultados.",

    "conclusion": "Conclusão geral da análise."
}}

REGRAS DO JSON:

- Não adicione propriedades extras.
- Não utilize markdown.
- Não escreva explicações fora do JSON.
- Utilize strings válidas.
- Utilize listas para strengths e challenges.
- Respeite os nomes dos campos.
- Não deixe campos textuais vazios.

"""


# ==================================================
# ANNUAL PLANNING ANALYST
# ==================================================

def analyze_annual_planning(analysis_data: dict) -> dict:

    """
    Analista de Desempenho Anual.

    Responsabilidades:

    - Interpretar resultados anuais.
    - Avaliar regularidade das horas.
    - Analisar a referência mensal.
    - Interpretar déficits e excedentes.
    - Identificar tendências.
    - Identificar pontos fortes.
    - Identificar desafios.
    - Produzir diagnóstico.
    - Apresentar conclusão analítica.

    Arquitetura:

    Django:
        Responsável pelos cálculos e indicadores.

    Gemini:
        Responsável pela interpretação dos dados.

    Retorno:
        Dicionário validado conforme o contrato
        de resposta do agente.
    """

    try:

        # ------------------------------------------
        # VALIDAÇÃO DOS DADOS
        # ------------------------------------------

        analysis_data = _validate_analysis_data(
            analysis_data
        )

        # ------------------------------------------
        # CONFIGURAÇÃO DO GEMINI
        # ------------------------------------------

        client = _get_gemini_client()

        model = settings.AI_SETTINGS.get(
            "GEMINI_MODEL",
            DEFAULT_MODEL
        )

        # ------------------------------------------
        # CONSTRUÇÃO DO PROMPT
        # ------------------------------------------

        prompt = _build_annual_analysis_prompt(
            analysis_data
        )

        # ------------------------------------------
        # EXECUÇÃO DO MODELO
        # ------------------------------------------

        response = client.models.generate_content(

            model=model,

            contents=prompt,

            config=types.GenerateContentConfig(

                temperature=0.3,

                response_mime_type="application/json"

            )

        )

        # ------------------------------------------
        # VALIDAÇÃO DA RESPOSTA
        # ------------------------------------------

        response_text = response.text

        if not response_text or not response_text.strip():

            raise ValueError(
                "O Gemini retornou uma resposta vazia."
            )

        result = json.loads(
            response_text
        )

        result = _validate_agent_response(
            result
        )

        # ------------------------------------------
        # LOG DE SUCESSO
        # ------------------------------------------

        logger.info(
            "Agente %s executado com sucesso.",
            AGENT_NAME
        )

        return result

    except json.JSONDecodeError as error:

        logger.exception(
            "Resposta JSON inválida do agente %s.",
            AGENT_NAME
        )

        return _build_error_response(
            "O Gemini retornou um JSON inválido."
        )

    except Exception as error:

        logger.exception(
            "Erro na execução do agente %s: %s",
            AGENT_NAME,
            error
        )

        return _build_error_response(
            "Não foi possível concluir a análise anual."
        )


# ==================================================
# RESPOSTA PADRONIZADA DE ERRO
# ==================================================

def _build_error_response(message: str) -> dict:

    """
    Retorna uma estrutura padronizada em caso de falha.

    Mantém compatibilidade com o contrato esperado
    pelos componentes posteriores da aplicação.
    """

    return {

        "agent": AGENT_NAME,

        "status": "ERROR",

        "title": "Falha na análise anual",

        "summary": message,

        "performance": (
            "A análise de desempenho não foi concluída."
        ),

        "strengths": [],

        "challenges": [
            "A análise precisa ser executada novamente."
        ],

        "diagnosis": (
            "Ocorreu uma falha durante o processamento "
            "dos dados anuais."
        ),

        "conclusion": (
            "Não foi possível concluir a análise anual."
        )

    }
