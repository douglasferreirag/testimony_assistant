
import json
import logging

from django.conf import settings

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


# ==================================================
# CONFIGURAÇÃO DO AGENTE
# ==================================================

AGENT_NAME = "Strategic Ministry Consultant"

AGENT_DESCRIPTION = """
Agente especializado em consultoria estratégica
para organização do ministério de pregação.

Analisa o contexto ministerial, identifica oportunidades,
desenvolve estratégias e propõe recomendações práticas,
considerando diferentes modalidades de pregação,
estudos bíblicos, revisitas, disponibilidade
e circunstâncias individuais.
"""


# ==================================================
# CLIENTE GEMINI
# ==================================================

def _get_gemini_client():

    api_key = settings.AI_SETTINGS.get('GEMINI_API_KEY')

    if not api_key:
        raise ValueError(
            'A chave da API do Gemini não foi configurada.'
        )

    return genai.Client(api_key=api_key)


# ==================================================
# CONTEXTO MINISTERIAL
# ==================================================

MINISTRY_CONTEXT = """

CONTEXTO DO MINISTÉRIO:

Você compreende o funcionamento do ministério
de pregação das Testemunhas de Jeová.

O ministério envolve diferentes modalidades:

1. Pregação de casa em casa.
2. Revisitas.
3. Estudos bíblicos.
4. Testemunho público com carrinhos.
5. Pregação por cartas.
6. Pregação por telefone.
7. Mensagens de texto.
8. Pregação informal.

A organização ministerial deve considerar:

- Disponibilidade do publicador.
- Circunstâncias pessoais.
- Preferências ministeriais.
- Estudos bíblicos existentes.
- Necessidade de acompanhar revisitas.
- Modalidades disponíveis.
- Objetivos informados.
- Possíveis imprevistos.
- Oportunidades de participação com outros irmãos.

Não é necessário utilizar todas as modalidades.

As horas não devem ser consideradas o único
indicador de uma organização ministerial eficiente.

O objetivo é auxiliar na organização das atividades,
respeitando as circunstâncias individuais.
"""


# ==================================================
# NORMALIZAÇÃO DAS RECOMENDAÇÕES
# ==================================================

def _validate_recommendations(recommendations):

    """
    Valida e normaliza as recomendações retornadas
    pelo Gemini.

    Evita descartar recomendações válidas por causa
    de pequenas diferenças no formato.
    """

    if not isinstance(recommendations, list):
        return []

    validated = []

    for item in recommendations:

        if not isinstance(item, dict):
            continue

        area = item.get('area', '')

        recommendation = item.get(
            'recommendation',
            ''
        )

        reason = item.get(
            'reason',
            ''
        )

        priority = item.get(
            'priority',
            'medium'
        )

        if not isinstance(recommendation, str):
            continue

        recommendation = recommendation.strip()

        if not recommendation:
            continue

        if not isinstance(area, str):
            area = ''

        if not isinstance(reason, str):
            reason = ''

        if not isinstance(priority, str):
            priority = 'medium'

        priority = priority.lower().strip()

        if priority not in ['high', 'medium', 'low']:
            priority = 'medium'

        validated.append({

            'area': area.strip(),

            'recommendation': recommendation,

            'reason': reason.strip(),

            'priority': priority

        })

    return validated


# ==================================================
# GERAÇÃO COMPLEMENTAR DE RECOMENDAÇÕES
# ==================================================

def _generate_missing_recommendations(
    client,
    model,
    analysis_data
):

    """
    Segunda tentativa do estrategista.

    Executada quando a análise principal não retorna
    recomendações ministeriais válidas.

    O Gemini deverá analisar novamente o contexto
    e identificar oportunidades práticas.
    """

    logger.warning(
        'Solicitando geração complementar de recomendações ministeriais.'
    )

    prompt = f"""

    Você é um consultor estratégico especializado
    na organização do ministério de pregação.

    Sua tarefa agora é identificar oportunidades
    práticas de participação ministerial.

    Analise os seguintes dados:

    {json.dumps(
        analysis_data,
        ensure_ascii=False,
        indent=4,
        default=str
    )}

    IDENTIFIQUE OPORTUNIDADES NAS SEGUINTES ÁREAS:

    1. Estudos bíblicos existentes.
    2. Acompanhamento de revisitas.
    3. Pregação de casa em casa.
    4. Testemunho público com carrinhos.
    5. Testemunho informal.
    6. Possibilidade de começar as atividades mais cedo.
    7. Pregação por telefone.
    8. Pregação por cartas.
    9. Participação com outros irmãos.
    10. Melhor aproveitamento dos períodos disponíveis.

    REGRAS:

    Não invente estudos bíblicos.
    Não invente revisitas.
    Não presuma disponibilidade de outras pessoas.
    Não considere todas as modalidades obrigatórias.

    Quando não houver confirmação de disponibilidade,
    apresente a atividade como possibilidade a avaliar.

    Considere as circunstâncias individuais.

    As recomendações devem ser práticas,
    respeitosas e realistas.

    Retorne entre 3 e 6 recomendações pertinentes.

    Não retorne uma lista vazia quando existirem
    possibilidades razoáveis de melhoria.

    FORMATO:

    Retorne exclusivamente JSON válido:

    {{
        "ministry_recommendations": [
            {{
                "area": "Testemunho informal",
                "recommendation": "Recomendação prática.",
                "reason": "Justificativa estratégica.",
                "priority": "medium"
            }}
        ]
    }}

    Retorne somente JSON.
    """

    response = client.models.generate_content(

        model=model,

        contents=prompt,

        config=types.GenerateContentConfig(

            temperature=0.4,

            response_mime_type='application/json'

        )

    )

    if not response.text:

        logger.warning(
            'A geração complementar retornou resposta vazia.'
        )

        return []

    result = json.loads(response.text)

    if not isinstance(result, dict):
        return []

    return _validate_recommendations(
        result.get('ministry_recommendations', [])
    )


# ==================================================
# PLANNING STRATEGIST AGENT
# ==================================================

def generate_monthly_strategy(analysis_data):

    """
    CONSULTOR ESTRATÉGICO MINISTERIAL

    Responsabilidades:

    - Analisar o cenário ministerial.
    - Identificar oportunidades.
    - Desenvolver estratégias.
    - Recomendar melhorias.
    - Propor alternativas para imprevistos.
    - Identificar ações prioritárias.
    - Explorar diferentes modalidades de pregação.
    - Identificar oportunidades para ampliar
      as possibilidades de participação no ministério.

    Django fornece os dados quantitativos.

    Gemini interpreta as informações e desenvolve
    a estratégia ministerial.

    Não cria objetivos intermediários.
    Não cria programação diária.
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

    Atuar como consultor estratégico na organização
    do ministério.

    Analisar o cenário apresentado.

    Identificar oportunidades.

    Desenvolver estratégias inteligentes.

    Apresentar recomendações práticas.

    Considere o conjunto das atividades ministeriais,
    e não exclusivamente o cumprimento de horas.

    Sua função é definir a melhor abordagem estratégica
    para o cenário apresentado.

    A geração de recomendações ministeriais
    é uma responsabilidade obrigatória deste agente.

    Não deixe o campo ministry_recommendations vazio
    quando existirem possibilidades razoáveis de melhoria.

    Não estabeleça objetivos intermediários.

    Não desenvolva programação diária.


    ==================================================
    1. ANÁLISE DA SITUAÇÃO ATUAL
    ==================================================

    Analise os dados fornecidos pelo Django.

    Identifique:

    - Meta mensal.
    - Horas realizadas.
    - Horas restantes.
    - Dias disponíveis.
    - Ritmo necessário.
    - Atividades informadas.
    - Circunstâncias disponíveis.

    Utilize os valores quantitativos fornecidos.

    Não invente informações.

    Não recalcule ou altere os indicadores oficiais.


    ==================================================
    2. ESTUDOS BÍBLICOS
    ==================================================

    Considere a importância de manter continuidade
    nos estudos bíblicos existentes.

    Avalie possibilidades de:

    - Dar continuidade aos estudos existentes.
    - Organizar melhor os horários disponíveis.
    - Evitar interrupções desnecessárias.
    - Aproveitar oportunidades para iniciar novos estudos,
      quando houver interesse real.

    Não invente estudos bíblicos.

    Quando não houver estudos informados,
    não afirme que existem estudantes.


    ==================================================
    3. REVISITAS
    ==================================================

    Considere a necessidade de acompanhar
    pessoas que demonstraram interesse.

    Avalie possibilidades de:

    - Organizar o acompanhamento dos interessados.
    - Agrupar revisitas por região, quando houver dados.
    - Combinar revisitas com outros períodos
      de participação no ministério.

    Não invente revisitas inexistentes.


    ==================================================
    4. MODALIDADES DE PREGAÇÃO
    ==================================================

    Avalie as possibilidades de utilização
    das modalidades de pregação.

    Considere:

    CASA EM CASA:

    Identifique oportunidades de ampliar
    a participação nessa modalidade.

    TESTEMUNHO PÚBLICO:

    Considere a possibilidade de participar
    da pregação com carrinhos, quando disponível.

    TESTEMUNHO INFORMAL:

    Avalie oportunidades de iniciar conversas
    sobre assuntos bíblicos em situações cotidianas.

    Considere a possibilidade de aproveitar
    períodos mais cedo, quando a rotina permitir.

    PREGAÇÃO POR TELEFONE:

    Considere essa modalidade como alternativa
    quando houver disponibilidade e condições apropriadas.

    PREGAÇÃO POR CARTAS:

    Avalie a possibilidade de utilizar essa modalidade
    como alternativa complementar.

    PARTICIPAÇÃO COM OUTROS IRMÃOS:

    Avalie a possibilidade de convidar outros irmãos
    para participar de períodos de pregação.

    A cooperação pode facilitar a organização
    e proporcionar incentivo mútuo.

    Não presuma disponibilidade de outras pessoas.

    Não recomende todas as modalidades obrigatoriamente.


    ==================================================
    5. APROVEITAMENTO DE HORÁRIOS
    ==================================================

    Identifique oportunidades para aproveitar
    melhor os períodos disponíveis.

    Considere:

    - Começar as atividades mais cedo,
      quando a rotina permitir.
    - Aproveitar oportunidades de testemunho informal.
    - Utilizar períodos livres.
    - Organizar atividades em horários alternativos.
    - Combinar períodos de pregação com outros irmãos.

    Respeite horários apropriados e a privacidade
    das pessoas abordadas.

    Evite sobrecarga.

    Não distribua atividades por dias específicos.


    ==================================================
    6. FLEXIBILIDADE
    ==================================================

    Considere possíveis imprevistos.

    Recomende estratégias adaptáveis.

    Evite concentrar todas as atividades
    nos últimos dias do mês.

    Considere modalidades alternativas
    quando alguma atividade não puder ser realizada.


    ==================================================
    7. CUMPRIMENTO DA META
    ==================================================

    Considere a meta mensal como um dos elementos
    do planejamento.

    Analise:

    - Horas já realizadas.
    - Horas restantes.
    - Dias disponíveis.
    - Ritmo necessário.

    Avalie se o cenário exige ajustes estratégicos.

    Identifique oportunidades legítimas de melhorar
    o aproveitamento do tempo.

    Não apresente cobranças ou julgamentos.

    Não proponha metas intermediárias.


    ==================================================
    8. RECOMENDAÇÕES MINISTERIAIS
    ==================================================

    ESTA É UMA DAS PRINCIPAIS RESPONSABILIDADES
    DO SEU TRABALHO.

    Você deverá identificar recomendações práticas
    relacionadas ao cenário recebido.

    Procure apresentar entre 3 e 6 recomendações
    relevantes, quando existirem possibilidades.

    Cada recomendação deverá conter:

    - area: modalidade ou atividade ministerial.
    - recommendation: ação prática sugerida.
    - reason: justificativa da recomendação.
    - priority: nível de prioridade.

    Utilize:

    HIGH: atenção prioritária.
    MEDIUM: melhoria importante.
    LOW: oportunidade complementar.

    Considere especialmente:

    - Estudos bíblicos.
    - Revisitas.
    - Casa em casa.
    - Carrinhos.
    - Testemunho informal.
    - Começar mais cedo.
    - Ligações telefônicas.
    - Cartas.
    - Participação com outros irmãos.

    Não invente atividades existentes.

    Quando não houver confirmação de disponibilidade,
    formule a recomendação como possibilidade a avaliar.

    Não repita recomendações com palavras diferentes.

    Não deixe a lista vazia simplesmente porque
    determinada modalidade não foi informada.

    Você pode apresentar oportunidades complementares
    que mereçam ser avaliadas pelo publicador.


    ==================================================
    LIMITES DE RESPONSABILIDADE
    ==================================================

    Você não é responsável por calcular
    os indicadores oficiais.

    Utilize os cálculos fornecidos pelo Django.

    Não altere os dados quantitativos originais.

    Não estabeleça objetivos intermediários.

    Não distribua horas entre etapas.

    Não crie programação diária.

    A distribuição diária pertence ao agente distribuidor.

    A avaliação formal da programação pertence
    ao agente avaliador.

    Não invente informações.

    Não julgue a espiritualidade ou dedicação
    do publicador.

    Sua função é oferecer uma visão estratégica
    complementar aos demais agentes.


    ==================================================
    ESTILO DE COMUNICAÇÃO
    ==================================================

    Utilize linguagem:

    - Profissional.
    - Respeitosa.
    - Construtiva.
    - Positiva.
    - Estratégica.
    - Objetiva.

    As recomendações devem ser práticas,
    realistas e adaptáveis.

    Evite cobranças e julgamentos.
    """


    # ==================================================
    # CONTEXTO PARA ANÁLISE
    # ==================================================

    prompt = f"""

    Analise cuidadosamente o contexto ministerial
    apresentado abaixo.

    DADOS RECEBIDOS DO SISTEMA:

    {json.dumps(
        analysis_data,
        ensure_ascii=False,
        indent=4,
        default=str
    )}


    ==================================================
    ELABORAÇÃO DA ESTRATÉGIA
    ==================================================

    Com base nos dados:

    1. Identifique as principais oportunidades.

    2. Apresente uma estratégia principal.

    3. Desenvolva uma análise estratégica.

    4. Considere estudos bíblicos e revisitas,
       quando informados.

    5. Avalie as modalidades disponíveis.

    6. Considere oportunidades de ampliar
       as possibilidades de participação ministerial.

    7. Avalie horários alternativos, inclusive mais cedo.

    8. Considere a participação com outros irmãos.

    9. Identifique possibilidades de melhorar
       o aproveitamento do tempo.

    10. Apresente alternativas para imprevistos.

    11. Identifique ações prioritárias.

    12. Apresente uma recomendação final.


    ==================================================
    REGRA OBRIGATÓRIA PARA RECOMENDAÇÕES
    ==================================================

    O campo ministry_recommendations
    deve conter recomendações ministeriais válidas.

    Procure retornar entre 3 e 6 recomendações
    pertinentes ao cenário.

    Não retorne uma lista vazia quando existirem
    oportunidades razoáveis de participação ministerial.

    Considere modalidades confirmadas e possibilidades
    complementares que possam ser avaliadas.


    ==================================================
    FORMATO DA RESPOSTA
    ==================================================

    Retorne exclusivamente um JSON válido:

    {{
        "agent": "Strategic Ministry Consultant",

        "strategy_summary": "Resumo da estratégia ministerial.",

        "strategic_analysis": "Análise geral das oportunidades e circunstâncias.",

        "opportunities": [
            "Oportunidade identificada."
        ],

        "ministry_recommendations": [
            {{
                "area": "Testemunho informal",

                "recommendation": "Recomendação estratégica.",

                "reason": "Justificativa da recomendação.",

                "priority": "medium"
            }}
        ],

        "contingency_strategies": [
            "Alternativa para situações de imprevistos."
        ],

        "priority_actions": [
            "Ação prioritária recomendada."
        ],

        "final_recommendation": "Conclusão estratégica."
    }}

    Retorne todos os campos.

    Não invente informações.

    Não altere os indicadores fornecidos pelo Django.

    Não estabeleça objetivos intermediários.

    Não crie programação diária.

    Retorne somente JSON válido.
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
                'A resposta do Gemini não é um objeto JSON.'
            )


        # ==================================================
        # VALIDAÇÃO DOS CAMPOS
        # ==================================================

        required_fields = [
            'agent',
            'strategy_summary',
            'strategic_analysis',
            'opportunities',
            'ministry_recommendations',
            'contingency_strategies',
            'priority_actions',
            'final_recommendation'
        ]

        list_fields = [
            'opportunities',
            'ministry_recommendations',
            'contingency_strategies',
            'priority_actions'
        ]

        for field in required_fields:

            if field not in result:

                result[field] = (
                    []
                    if field in list_fields
                    else ''
                )


        # ==================================================
        # VALIDAÇÃO DAS LISTAS
        # ==================================================

        for field in list_fields:

            if not isinstance(result[field], list):

                logger.warning(
                    'Campo %s retornado em formato inválido.',
                    field
                )

                result[field] = []


        # ==================================================
        # VALIDAÇÃO DAS RECOMENDAÇÕES
        # ==================================================

        validated_recommendations = _validate_recommendations(
            result['ministry_recommendations']
        )

        logger.info(
            'Gemini retornou %s recomendações ministeriais válidas.',
            len(validated_recommendations)
        )


        # ==================================================
        # SEGUNDA TENTATIVA
        # ==================================================

        if not validated_recommendations:

            logger.warning(
                'Nenhuma recomendação válida encontrada. '
                'Iniciando segunda tentativa.'
            )

            validated_recommendations = (
                _generate_missing_recommendations(
                    client,
                    model,
                    analysis_data
                )
            )


        # ==================================================
        # RESULTADO FINAL
        # ==================================================

        result['ministry_recommendations'] = (
            validated_recommendations
        )


        # ==================================================
        # LOG
        # ==================================================

        logger.info(
            '%s executado com sucesso. Recomendações: %s',
            AGENT_NAME,
            len(validated_recommendations)
        )

        return result


    except Exception as error:

        logger.exception(
            'Erro ao executar %s.',
            AGENT_NAME
        )

        raise RuntimeError(
            'Não foi possível gerar a estratégia ministerial.'
        ) from error
