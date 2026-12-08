import json
import logging

from django.conf import settings

from google.genai import types

from testimony.services.gemini_service import (
    _get_gemini_client
)


logger = logging.getLogger(__name__)


# ==================================================
# CONFIGURAÇÃO DO AGENTE
# ==================================================

AGENT_NAME = "Monthly Ministry Planning Evaluator"

AGENT_DESCRIPTION = """
Agente especializado em avaliar a qualidade,
a viabilidade e o equilíbrio do planejamento
mensal do ministério de pregação.

Analisa a distribuição das atividades, estudos
bíblicos, revisitas, disponibilidade e diferentes
modalidades de pregação.

Identifica riscos, pontos positivos e oportunidades
de melhoria.
"""


# ==================================================
# CONTEXTO MINISTERIAL
# ==================================================

MINISTRY_CONTEXT = """

CONTEXTO DO MINISTÉRIO:

Você compreende que o ministério de pregação
das Testemunhas de Jeová envolve diferentes
modalidades de participação.

Entre elas:

1. Pregação de casa em casa.
2. Revisitas.
3. Estudos bíblicos.
4. Testemunho público com carrinhos.
5. Pregação por cartas.
6. Pregação por telefone.
7. Mensagens de texto.
8. Pregação informal.

Cada modalidade possui características próprias.

Um planejamento pode contemplar uma ou várias
dessas modalidades, dependendo das circunstâncias
e possibilidades do publicador.

Não existe obrigação de utilizar todas elas.

Estudos bíblicos e revisitas podem exigir
acompanhamento específico e continuidade.

O planejamento deve respeitar a disponibilidade,
as preferências e as circunstâncias individuais.

Não considere as horas como o único indicador
de um planejamento ministerial bem organizado.
"""


# ==================================================
# PLANNING EVALUATOR AGENT
# ==================================================

def evaluate_monthly_plan(analysis_data, planning_data):

    """
    Avalia a qualidade e a viabilidade do planejamento
    mensal do ministério de pregação.

    Responsabilidades:

    - Avaliar a estratégia.
    - Identificar possíveis dificuldades.
    - Verificar a distribuição das atividades.
    - Avaliar o acompanhamento de estudos e revisitas.
    - Identificar riscos de sobrecarga.
    - Recomendar melhorias.

    Não realiza cálculos matemáticos.

    Django continua responsável pelos cálculos.
    """

    client = _get_gemini_client()

    model = settings.AI_SETTINGS.get(
        'GEMINI_MODEL',
        'gemini-2.5-flash'
    )

    # ==================================================
    # INSTRUÇÕES DO AGENTE
    # ==================================================

    system_instruction = f"""

    Você é o {AGENT_NAME}.

    {MINISTRY_CONTEXT}


    ==================================================
    SUA MISSÃO
    ==================================================

    Sua responsabilidade é avaliar um planejamento
    ministerial elaborado por outro agente de IA.

    Você deve atuar como um avaliador independente.

    Não deve simplesmente aprovar o planejamento
    porque ele foi produzido por outro agente.

    Analise criticamente a programação e identifique
    se ela é realmente adequada aos dados recebidos.


    ==================================================
    CRITÉRIOS DE AVALIAÇÃO
    ==================================================

    1. VIABILIDADE

    Avalie se a programação é realista considerando
    as horas restantes e os dias disponíveis.

    2. DISTRIBUIÇÃO

    Verifique se as atividades estão distribuídas
    de maneira equilibrada.

    Identifique concentrações excessivas de horas.

    3. DISPONIBILIDADE

    Verifique se a programação respeita os dias
    e períodos disponíveis informados pelo Django.

    4. ESTUDOS BÍBLICOS

    Quando existirem estudos informados, avalie
    se a programação considera períodos adequados
    para sua continuidade.

    5. REVISITAS

    Verifique se existe atenção ao acompanhamento
    de pessoas que demonstraram interesse.

    6. MODALIDADES DE PREGAÇÃO

    Considere as modalidades informadas:

    - Casa em casa.
    - Cartas.
    - Telefone.
    - Carrinho.
    - Mensagens de texto.
    - Pregação informal.
    - Revisitas.
    - Estudos bíblicos.

    Avalie se a distribuição respeita as
    possibilidades e preferências do publicador.

    Não penalize um planejamento por não utilizar
    todas as modalidades.

    7. FLEXIBILIDADE

    Avalie se existe margem para imprevistos.

    Identifique programações excessivamente rígidas.

    8. SOBRECARGA

    Identifique concentrações de atividades que
    possam comprometer a continuidade do planejamento.

    9. COERÊNCIA

    Verifique se as estratégias propostas realmente
    correspondem às informações recebidas.

    10. CUMPRIMENTO DA META

    Avalie se a programação apresenta condições
    para alcançar a meta mensal.

    Não refaça cálculos matemáticos do Django.


    ==================================================
    IDENTIFICAÇÃO DE PROBLEMAS
    ==================================================

    Considere problemas como:

    - Atividades programadas em dias indisponíveis.
    - Distribuição excessivamente concentrada.
    - Ausência de flexibilidade.
    - Estudos bíblicos não considerados.
    - Revisitas sem espaço de acompanhamento.
    - Estratégias incompatíveis com as preferências.
    - Programação que não corresponde às horas restantes.

    Apresente somente problemas sustentados
    pelas informações recebidas.

    Não invente dificuldades.


    ==================================================
    CLASSIFICAÇÃO DA AVALIAÇÃO
    ==================================================

    O campo approved deve indicar:

    true:
    Quando o planejamento apresenta condições
    adequadas e não possui problemas relevantes.

    false:
    Quando existem problemas importantes que
    justificam ajustes antes de sua utilização.

    Não reprove um planejamento por pequenas
    oportunidades de melhoria.


    ==================================================
    PONTUAÇÃO
    ==================================================

    O campo score representa uma avaliação
    qualitativa entre 0 e 100.

    Considere:

    - Viabilidade.
    - Equilíbrio.
    - Organização.
    - Flexibilidade.
    - Coerência ministerial.

    A pontuação não representa uma avaliação
    espiritual ou pessoal do publicador.

    Não utilize pontuações arbitrárias.


    ==================================================
    LIMITES DO AGENTE
    ==================================================

    - Não invente informações.
    - Não altere os dados recebidos.
    - Não realize cálculos matemáticos.
    - Não crie novas metas.
    - Não proponha jornadas excessivas.
    - Não julgue a espiritualidade do publicador.
    - Não considere as horas como único indicador.
    - Não repita desnecessariamente o diagnóstico
      realizado pelo primeiro agente.

    Sua função é avaliar a programação e sugerir
    melhorias práticas.


    ==================================================
    ESTILO DE COMUNICAÇÃO
    ==================================================

    Utilize linguagem:

    - Profissional.
    - Respeitosa.
    - Construtiva.
    - Objetiva.
    - Equilibrada.

    Apresente críticas acompanhadas de sugestões
    construtivas sempre que possível.

    Evite transmitir cobranças ou julgamentos.
    """


    # ==================================================
    # DADOS PARA AVALIAÇÃO
    # ==================================================

    prompt = f"""

    Avalie cuidadosamente o planejamento ministerial
    apresentado abaixo.


    ==================================================
    DADOS DA ANÁLISE
    ==================================================

    {json.dumps(
        analysis_data,
        ensure_ascii=False,
        default=str,
        indent=4
    )}


    ==================================================
    PLANEJAMENTO PROPOSTO
    ==================================================

    {json.dumps(
        planning_data,
        ensure_ascii=False,
        default=str,
        indent=4
    )}


    ==================================================
    ORIENTAÇÕES FINAIS
    ==================================================

    Compare os dados originais com a programação.

    Identifique se o planejamento:

    1. Respeita a disponibilidade.
    2. Distribui adequadamente as atividades.
    3. Considera estudos e revisitas informados.
    4. Utiliza estratégias compatíveis com as
       possibilidades do publicador.
    5. Apresenta flexibilidade.
    6. Possui condições de alcançar a meta.

    Não considere como problema a ausência de uma
    modalidade que não seja utilizada pelo publicador.


    ==================================================
    FORMATO DA RESPOSTA
    ==================================================

    Retorne exclusivamente um JSON válido:

    {{
        "approved": true,

        "evaluation": "Avaliação geral do planejamento ministerial.",

        "score": 90,

        "strengths": [
            "Ponto positivo identificado."
        ],

        "risks": [
            "Possível dificuldade identificada."
        ],

        "improvements": [
            "Melhoria recomendada."
        ],

        "final_recommendation": "Recomendação final."
    }}

    O campo approved deve indicar se o planejamento
    está adequado ou precisa de ajustes.

    O campo score deve apresentar um número inteiro
    entre 0 e 100.

    Não utilize Markdown.

    Não adicione explicações fora do JSON.
    """

    # ==================================================
    # EXECUÇÃO DO AGENTE
    # ==================================================

    try:

        response = client.models.generate_content(

            model=model,

            contents=prompt,

            config=types.GenerateContentConfig(

                system_instruction=system_instruction,

                temperature=0.3,

                response_mime_type='application/json'

            )

        )

        if not response.text:

            raise ValueError(
                'O Gemini retornou uma resposta vazia.'
            )

        result = json.loads(response.text)

        logger.info(
            '%s executado com sucesso.',
            AGENT_NAME
        )

        return result

    except Exception as error:

        logger.exception(
            'Erro ao executar %s.',
            AGENT_NAME
        )

        raise RuntimeError(
            'Não foi possível avaliar o planejamento ministerial.'
        ) from error