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
# NORMALIZAÇÃO DAS MELHORIAS
# ==================================================

def normalize_improvements(improvements):
    """
    Normaliza a lista de melhorias recebida do Gemini.

    Remove valores vazios e recomendações duplicadas.
    """

    if not isinstance(improvements, list):
        return []

    normalized = []
    seen = set()

    for improvement in improvements:

        if not isinstance(improvement, str):
            continue

        improvement = improvement.strip()

        if not improvement:
            continue

        normalized_key = improvement.casefold()

        if normalized_key in seen:
            continue

        seen.add(normalized_key)

        normalized.append(improvement)

    return normalized


# ==================================================
# COMPLEMENTAÇÃO DAS MELHORIAS
# ==================================================

def ensure_minimum_improvements(
    improvements,
    analysis_data,
    planning_data
):
    """
    Garante pelo menos duas melhorias recomendadas.

    Preserva as recomendações produzidas pelo Gemini.

    Caso existam menos de duas, acrescenta sugestões
    construtivas e compatíveis com o planejamento.

    Não inventa problemas ou dificuldades.
    """

    improvements = normalize_improvements(improvements)

    if len(improvements) >= 2:
        return improvements

    analysis_data = (
        analysis_data
        if isinstance(analysis_data, dict)
        else {}
    )

    planning_data = (
        planning_data
        if isinstance(planning_data, dict)
        else {}
    )

    fallback_improvements = [

        (
            "Reavalie o planejamento ao longo do mês, "
            "observando se a distribuição das horas "
            "continua adequada às circunstâncias e "
            "à disponibilidade. Pequenos ajustes podem "
            "ajudar a manter uma programação flexível."
        ),

        (
            "Preserve uma margem de flexibilidade na "
            "programação para acomodar imprevistos, "
            "alterações de disponibilidade ou outras "
            "necessidades que possam surgir durante "
            "o mês."
        ),

        (
            "Considere a continuidade das atividades "
            "que exigem acompanhamento, como estudos "
            "bíblicos e revisitas, reservando períodos "
            "adequados quando essas atividades fizerem "
            "parte da rotina."
        ),

        (
            "Observe se as modalidades de pregação "
            "selecionadas continuam adequadas às "
            "preferências e possibilidades. A "
            "programação pode ser adaptada conforme "
            "as circunstâncias mudarem."
        ),

        (
            "Acompanhe a distribuição das horas durante "
            "o mês para identificar antecipadamente "
            "se algum ajuste na programação poderá "
            "tornar a rotina mais equilibrada."
        )

    ]

    existing_text = " ".join(improvements).casefold()

    for suggestion in fallback_improvements:

        if len(improvements) >= 2:
            break

        suggestion_start = suggestion[:55].casefold()

        if suggestion_start in existing_text:
            continue

        improvements.append(suggestion)

        existing_text += " " + suggestion.casefold()

    logger.info(
        "Lista de melhorias normalizada: %s recomendação(ões).",
        len(improvements)
    )

    return improvements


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

    Deve apresentar pelo menos duas melhorias
    recomendadas, quando houver informações suficientes
    para formular sugestões construtivas.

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

    Diferencie problemas reais de oportunidades
    opcionais de aperfeiçoamento.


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
    MELHORIAS RECOMENDADAS
    ==================================================

    Este critério é especialmente importante.

    O campo improvements deve conter:

    - No mínimo DUAS melhorias distintas.
    - Preferencialmente entre DUAS e QUATRO sugestões.
    - Recomendações práticas e construtivas.
    - Sugestões relacionadas ao planejamento analisado.
    - Orientações que possam ser aplicadas na prática.

    NÃO retorne apenas uma melhoria.

    Cada melhoria deve abordar um aspecto diferente.

    Exemplos de aspectos que podem ser considerados:

    1. Flexibilidade da programação.
    2. Distribuição equilibrada das horas.
    3. Acompanhamento de estudos bíblicos.
    4. Continuidade das revisitas.
    5. Adaptação às disponibilidades.
    6. Aproveitamento de oportunidades ministeriais.
    7. Revisão periódica do planejamento.
    8. Preservação de períodos livres.

    IMPORTANTE:

    Não é necessário encontrar problemas para
    recomendar melhorias.

    Mesmo quando o planejamento estiver aprovado,
    identifique pelo menos duas oportunidades
    construtivas de aperfeiçoamento.

    Uma oportunidade de melhoria não significa
    necessariamente que exista uma falha.

    Não crie recomendações artificiais apenas
    para preencher a quantidade solicitada.

    Não repita a mesma orientação com palavras
    diferentes.

    Não recomende aumentar as horas como solução
    automática para qualquer situação.

    Não transforme o planejamento em uma obrigação
    rígida ou excessivamente exigente.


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
    INSTRUÇÃO OBRIGATÓRIA SOBRE MELHORIAS
    ==================================================

    Retorne pelo menos DUAS melhorias no campo
    "improvements".

    As melhorias devem ser distintas entre si.

    Mesmo que o planejamento esteja muito bom,
    apresente duas oportunidades de aperfeiçoamento.

    Não confunda oportunidade de melhoria com problema.

    Não retorne uma lista contendo somente um item.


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
            "Primeira melhoria recomendada.",
            "Segunda melhoria recomendada."
        ],

        "final_recommendation": "Recomendação final."
    }}

    O campo approved deve indicar se o planejamento
    está adequado ou precisa de ajustes.

    O campo score deve apresentar um número inteiro
    entre 0 e 100.

    O campo improvements deve conter pelo menos
    duas recomendações distintas.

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

        if not isinstance(result, dict):

            raise ValueError(
                'A resposta do Gemini não possui um objeto JSON válido.'
            )

        # ==================================================
        # NORMALIZAÇÃO DAS MELHORIAS
        # ==================================================

        result['improvements'] = ensure_minimum_improvements(

            improvements=result.get('improvements', []),

            analysis_data=analysis_data,

            planning_data=planning_data

        )

        # ==================================================
        # NORMALIZAÇÃO DOS DEMAIS CAMPOS
        # ==================================================

        if not isinstance(result.get('strengths'), list):
            result['strengths'] = []

        if not isinstance(result.get('risks'), list):
            result['risks'] = []

        if not isinstance(result.get('approved'), bool):
            result['approved'] = True

        try:

            result['score'] = int(result.get('score', 0))

        except (ValueError, TypeError):

            result['score'] = 0

        result['score'] = max(
            0,
            min(100, result['score'])
        )

        if not isinstance(result.get('evaluation'), str):
            result['evaluation'] = ''

        if not isinstance(result.get('final_recommendation'), str):
            result['final_recommendation'] = ''

        # ==================================================
        # LOG
        # ==================================================

        logger.info(
            '%s executado com sucesso. '
            'Melhorias disponíveis: %s.',
            AGENT_NAME,
            len(result['improvements'])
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