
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
desenvolve estratégias e orienta a distribuição
equilibrada das horas ao longo do mês.

Considera diferentes modalidades de pregação,
estudos bíblicos, disponibilidade,
circunstâncias individuais, flexibilidade e descanso.
"""


# ==================================================
# CATEGORIAS MINISTERIAIS
# ==================================================

MINISTRY_CATEGORIES = [
    "Cartas",
    "Telefone",
    "Casa em casa",
    "Mensagens de texto",
    "WhatsApp",
    "Estudos bíblicos",
    "Revistas",
    "Testemunho de rua"
]


# ==================================================
# CONFIGURAÇÃO DAS RECOMENDAÇÕES
# ==================================================

# Quantidade de recomendações candidatas
# que o Gemini deverá gerar.

MIN_RECOMMENDATIONS = 4
MAX_RECOMMENDATIONS = 6

# Quantidade de recomendações que serão
# exibidas pelo sistema.

DISPLAY_RECOMMENDATIONS = 2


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

O ministério envolve diferentes modalidades
e oportunidades de participação.

CATEGORIAS OFICIAIS DE OPORTUNIDADES:

1. Cartas:
   Pregação por correspondência.

2. Telefone:
   Conversas sobre assuntos bíblicos por telefone.

3. Casa em casa:
   Participação na pregação de casa em casa.

4. Mensagens de texto:
   Compartilhamento de mensagens bíblicas por texto.

5. WhatsApp:
   Conversas sobre assuntos bíblicos pelo aplicativo,
   respeitando a privacidade e a receptividade das pessoas.

6. Estudos bíblicos:
   Continuidade dos estudos existentes
   e possibilidade de iniciar novos estudos.

7. Revistas:
   Utilização das revistas e publicações bíblicas
   na atividade de pregação.

8. Testemunho de rua:
   Participação no testemunho em locais públicos.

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

As oito categorias devem ser consideradas
durante a identificação de oportunidades.

Entretanto, não é necessário recomendar
a utilização de todas as modalidades.

Uma oportunidade representa uma possibilidade
que pode ser avaliada pelo publicador.

Não significa uma atividade obrigatória.

Não invente atividades já existentes,
estudantes, contatos ou disponibilidade.

O objetivo é auxiliar na organização das atividades,
respeitando as circunstâncias individuais.
"""


# ==================================================
# NORMALIZAÇÃO DAS RECOMENDAÇÕES
# ==================================================

def _validate_recommendations(recommendations):

    """
    Normaliza as recomendações ministeriais.

    Responsabilidades:

    - Validar a estrutura dos dados.
    - Normalizar os textos.
    - Validar prioridades.
    - Eliminar recomendações duplicadas.
    - Preservar recomendações diferentes
      de uma mesma categoria.

    O agente entrega recomendações candidatas.

    A seleção de exatamente duas recomendações
    será responsabilidade da view.
    """

    if not isinstance(recommendations, list):
        return []

    validated = []

    seen = set()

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

        if not isinstance(area, str):
            continue

        if not isinstance(recommendation, str):
            continue

        if not isinstance(reason, str):
            continue

        if not isinstance(priority, str):
            priority = 'medium'

        area = area.strip()

        recommendation = recommendation.strip()

        reason = reason.strip()

        priority = priority.lower().strip()

        if not area or not recommendation:
            continue

        if priority not in ['high', 'medium', 'low']:
            priority = 'medium'

        # ------------------------------------------
        # ELIMINAR DUPLICIDADES
        # ------------------------------------------

        unique_key = (
            area.lower(),
            recommendation.lower()
        )

        if unique_key in seen:
            continue

        seen.add(unique_key)

        validated.append({

            'area': area,

            'recommendation': recommendation,

            'reason': reason,

            'priority': priority

        })

    return validated


# ==================================================
# NORMALIZAÇÃO DAS OPORTUNIDADES
# ==================================================

def _validate_opportunities(opportunities):

    """
    Normaliza as oportunidades identificadas.

    Cada oportunidade deve possuir uma categoria
    e uma descrição objetiva.
    """

    if not isinstance(opportunities, list):
        return []

    validated = []

    seen = set()

    for item in opportunities:

        if not isinstance(item, dict):
            continue

        area = item.get('area', '')

        description = item.get(
            'description',
            ''
        )

        if not isinstance(area, str):
            continue

        if not isinstance(description, str):
            continue

        area = area.strip()

        description = description.strip()

        if not area or not description:
            continue

        unique_key = (
            area.lower(),
            description.lower()
        )

        if unique_key in seen:
            continue

        seen.add(unique_key)

        validated.append({

            'area': area,

            'description': description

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
    Solicita uma nova geração de recomendações
    caso a primeira resposta não contenha
    recomendações ministeriais válidas.
    """

    logger.warning(
        'Solicitando geração complementar de recomendações ministeriais.'
    )

    prompt = f"""

    Você é um consultor estratégico especializado
    na organização do ministério de pregação.

    Sua tarefa é identificar recomendações práticas
    e diversificadas para o cenário apresentado.

    DADOS DO PLANEJAMENTO:

    {json.dumps(
        analysis_data,
        ensure_ascii=False,
        indent=4,
        default=str
    )}

    CATEGORIAS QUE DEVEM SER CONSIDERADAS:

    1. Cartas.
    2. Telefone.
    3. Casa em casa.
    4. Mensagens de texto.
    5. WhatsApp.
    6. Estudos bíblicos.
    7. Revistas.
    8. Testemunho de rua.

    IDENTIFIQUE RECOMENDAÇÕES PERTINENTES.

    Procure gerar entre 4 e 6 recomendações
    diferentes e relevantes.

    O sistema exibirá somente duas recomendações
    selecionadas aleatoriamente entre as recomendações
    válidas geradas nesta estratégia.

    Portanto, apresente alternativas diversificadas,
    sem repetir a mesma orientação com outras palavras.

    REGRAS:

    - Não invente estudos bíblicos.
    - Não invente revisitas.
    - Não invente contatos existentes.
    - Não presuma disponibilidade de outras pessoas.
    - Não considere todas as modalidades obrigatórias.
    - Não apresente uma modalidade como atividade
      já realizada quando ela não foi informada.
    - Quando não houver confirmação de disponibilidade,
      apresente a atividade como possibilidade a avaliar.
    - Considere as circunstâncias individuais.
    - Evite recomendações genéricas.
    - Não apresente cobranças ou julgamentos.
    - Não transforme recomendações em metas obrigatórias.

    Cada recomendação deve conter:

    area:
        Nome da modalidade ou atividade ministerial.

    recommendation:
        Orientação prática e objetiva.

    reason:
        Justificativa da recomendação.

    priority:
        high, medium ou low.

    FORMATO:

    Retorne exclusivamente JSON válido:

    {{
        "ministry_recommendations": [
            {{
                "area": "Estudos bíblicos",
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

            temperature=0.5,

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
    - Gerar recomendações ministeriais diversificadas.
    - Propor alternativas para imprevistos.
    - Identificar ações prioritárias.
    - Explorar as oito modalidades de pregação.
    - Avaliar a situação das horas.
    - Orientar a distribuição equilibrada das horas.
    - Avaliar oportunidades de descanso e flexibilidade.

    Django fornece os dados quantitativos.

    Gemini interpreta as informações e desenvolve
    a estratégia ministerial.

    Não realiza cálculos quantitativos.
    Não distribui horas por dia.
    Não cria programação diária.

    RECOMENDAÇÕES:

    O agente gera de 4 a 6 recomendações candidatas.

    A view seleciona exatamente duas recomendações
    para apresentação nos cards de cada planejamento.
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

    Você também deverá orientar o próximo agente
    sobre a melhor maneira de distribuir as horas
    restantes ao longo do mês.

    Não distribua as horas diretamente.

    Não estabeleça objetivos intermediários.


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
    - Situação atual em relação à meta.

    Utilize os valores quantitativos fornecidos.

    Não invente informações.

    Não recalcule ou altere os indicadores oficiais.

    Considere se o publicador está:

    - Em situação confortável em relação à meta.
    - Com um pequeno atraso.
    - Com um atraso que exige maior organização.
    - Em situação que exige atenção especial.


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
    4. OPORTUNIDADES MINISTERIAIS
    ==================================================

    Considere as oito categorias oficiais:

    1. CARTAS
       Pregação por correspondência.

    2. TELEFONE
       Conversas sobre assuntos bíblicos por telefone.

    3. CASA EM CASA
       Participação na pregação de casa em casa.

    4. MENSAGENS DE TEXTO
       Compartilhamento de mensagens bíblicas por texto.

    5. WHATSAPP
       Conversas sobre assuntos bíblicos pelo aplicativo.

    6. ESTUDOS BÍBLICOS
       Continuidade dos estudos existentes
       e possibilidade de iniciar novos estudos.

    7. REVISTAS
       Utilização de revistas e publicações bíblicas.

    8. TESTEMUNHO DE RUA
       Participação no testemunho em locais públicos.

    REGRAS IMPORTANTES:

    Considere todas as oito categorias
    durante a análise.

    Identifique somente as oportunidades
    pertinentes ao cenário.

    Não é obrigatório recomendar todas as modalidades.

    Não invente atividades já realizadas.

    Não invente estudos bíblicos ou contatos.

    Não presuma disponibilidade de outras pessoas.

    Quando não houver confirmação,
    apresente a oportunidade como possibilidade.

    Evite descrições genéricas.

    Cada oportunidade deve explicar concretamente
    como aquela modalidade poderia ser aproveitada.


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
    6. DISTRIBUIÇÃO ESTRATÉGICA DE HORAS
    ==================================================

    Esta seção orientará o agente distribuidor de horas.

    Avalie o contexto quantitativo e defina
    a abordagem estratégica mais adequada.

    CONSIDERE:

    - Quantidade de horas restantes.
    - Quantidade de dias disponíveis.
    - Ritmo necessário para alcançar a meta.
    - Situação atual em relação à meta.
    - Possibilidade de distribuir as horas
      de maneira variável.
    - Necessidade de preservar flexibilidade.
    - Possibilidade de deixar dias livres.
    - Existência de margem para imprevistos.

    REGRAS PARA DESCANSO:

    O descanso NÃO deve ser distribuído automaticamente.

    Quando o publicador estiver em uma situação confortável
    em relação à meta, considere a possibilidade
    de reservar alguns dias para descanso.

    Quando estiver com pequeno atraso,
    avalie se ainda existe margem para dias livres.

    Quando houver atraso significativo,
    recomende uma distribuição que aproveite melhor
    os dias disponíveis.

    Não recomende descanso excessivo
    quando isso tornar o cumprimento da meta
    desnecessariamente difícil.

    Entretanto, não elimine completamente
    a possibilidade de descanso apenas porque
    existe atraso.

    O descanso deve ser avaliado conforme
    a realidade apresentada.

    Não considere que todos os dias precisam
    obrigatoriamente possuir horas planejadas.

    Não exija a mesma quantidade de horas
    em todos os dias.

    A distribuição deverá ser equilibrada,
    adaptável e realista.

    IMPORTANTE:

    Você não deverá determinar a quantidade exata
    de horas de cada dia.

    Essa responsabilidade pertence ao distribuidor.

    Sua responsabilidade é fornecer a orientação
    estratégica que permitirá ao distribuidor
    tomar decisões coerentes.


    ==================================================
    7. FLEXIBILIDADE
    ==================================================

    Considere possíveis imprevistos.

    Recomende estratégias adaptáveis.

    Evite concentrar todas as atividades
    nos últimos dias do mês.

    Considere modalidades alternativas
    quando alguma atividade não puder ser realizada.

    Oriente o distribuidor a preservar
    uma margem de flexibilidade sempre que possível.

    A flexibilidade deverá ser proporcional
    à situação das horas restantes.


    ==================================================
    8. CUMPRIMENTO DA META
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
    9. RECOMENDAÇÕES MINISTERIAIS
    ==================================================

    ESTA É UMA RESPONSABILIDADE IMPORTANTE.

    Gere entre 4 e 6 recomendações ministeriais
    candidatas, sempre que existirem possibilidades
    razoáveis no cenário apresentado.

    O SISTEMA EXIBIRÁ EXATAMENTE DUAS
    RECOMENDAÇÕES POR ESTRATÉGIA GERADA.

    A seleção será realizada aleatoriamente
    pela aplicação Django.

    Portanto, sua responsabilidade é fornecer
    um conjunto diversificado de recomendações
    pertinentes ao cenário.

    NÃO selecione as duas recomendações que
    serão exibidas.

    NÃO limite sua resposta a duas recomendações.

    Cada recomendação deverá conter:

    - area: modalidade ou atividade ministerial.
    - recommendation: ação prática sugerida.
    - reason: justificativa da recomendação.
    - priority: nível de prioridade.

    Utilize:

    HIGH: atenção prioritária.
    MEDIUM: melhoria importante.
    LOW: oportunidade complementar.

    Considere as oito categorias oficiais.

    Também poderá considerar:

    - Revisitas.
    - Testemunho informal.
    - Organização dos horários.
    - Participação com outros irmãos.
    - Continuidade das atividades existentes.

    Não repita recomendações.

    Não gere várias recomendações praticamente iguais
    apenas para aumentar a quantidade.

    Procure variar as categorias e abordagens.

    Não recomende atividades incompatíveis
    com o contexto apresentado.

    Quando não houver confirmação de disponibilidade,
    formule a recomendação como possibilidade a avaliar.

    Não transforme recomendações em obrigações.

    Não utilize linguagem de cobrança.


    ==================================================
    LIMITES DE RESPONSABILIDADE
    ==================================================

    Você não é responsável por calcular
    os indicadores oficiais.

    Utilize os cálculos fornecidos pelo Django.

    Não estabeleça objetivos intermediários.

    Não distribua horas entre dias.

    Não crie programação diária.

    Não invente informações.

    Não julgue a espiritualidade ou dedicação
    do publicador.

    Sua função é oferecer uma visão estratégica
    complementar aos demais agentes.

    A distribuição diária pertence ao agente distribuidor.

    A avaliação formal da programação pertence
    ao agente avaliador.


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

    5. Avalie as oito categorias oficiais
       de oportunidades ministeriais.

    6. Identifique possibilidades concretas
       relacionadas às modalidades pertinentes.

    7. Avalie horários alternativos, inclusive mais cedo.

    8. Considere a participação com outros irmãos.

    9. Identifique possibilidades de melhorar
       o aproveitamento do tempo.

    10. Apresente alternativas para imprevistos.

    11. Identifique ações prioritárias.

    12. Avalie a situação das horas e oriente
        a estratégia de distribuição.

    13. Considere a possibilidade de descanso
        conforme a situação apresentada.

    14. Apresente uma recomendação final.


    ==================================================
    REGRA OBRIGATÓRIA PARA OPORTUNIDADES
    ==================================================

    O campo opportunities deverá apresentar
    oportunidades ministeriais identificadas.

    Considere as categorias:

    - Cartas.
    - Telefone.
    - Casa em casa.
    - Mensagens de texto.
    - WhatsApp.
    - Estudos bíblicos.
    - Revistas.
    - Testemunho de rua.

    Utilize o seguinte formato para cada oportunidade:

    {{
        "area": "Nome da modalidade",
        "description": "Descrição da oportunidade identificada."
    }}

    Não é necessário retornar as oito categorias
    se algumas não forem pertinentes.

    Não apresente oportunidades como atividades
    já existentes sem confirmação.

    Diferencie possibilidades de atividades confirmadas.


    ==================================================
    REGRA OBRIGATÓRIA PARA RECOMENDAÇÕES
    ==================================================

    O campo ministry_recommendations
    deverá conter entre 4 e 6 recomendações candidatas,
    quando existirem possibilidades razoáveis.

    O sistema exibirá exatamente duas recomendações
    selecionadas aleatoriamente pela view.

    As recomendações devem ser diversificadas
    e pertinentes ao contexto.

    Cada recomendação deverá apresentar:

    - area.
    - recommendation.
    - reason.
    - priority.

    Não repita recomendações.

    Não retorne uma lista vazia quando existirem
    oportunidades razoáveis de participação ministerial.


    ==================================================
    REGRA PARA ORIENTAÇÃO DO DISTRIBUIDOR
    ==================================================

    O campo distribution_guidance deverá orientar
    o agente responsável pela distribuição das horas.

    Deve apresentar:

    - Estratégia de distribuição recomendada.
    - Avaliação da necessidade de descanso.
    - Nível de flexibilidade possível.
    - Orientação para evitar sobrecarga.
    - Considerações sobre imprevistos.

    Não informe horas exatas por dia.

    Não crie calendário.

    Não determine dias específicos de descanso.

    Não invente dados quantitativos.

    Utilize a situação real apresentada pelo Django.


    ==================================================
    FORMATO DA RESPOSTA
    ==================================================

    Retorne exclusivamente um JSON válido:

    {{
        "agent": "Strategic Ministry Consultant",

        "strategy_summary": "Resumo da estratégia ministerial.",

        "strategic_analysis": "Análise geral das oportunidades e circunstâncias.",

        "opportunities": [
            {{
                "area": "Cartas",
                "description": "Possibilidade identificada."
            }}
        ],

        "ministry_recommendations": [
            {{
                "area": "Casa em casa",
                "recommendation": "Recomendação estratégica.",
                "reason": "Justificativa da recomendação.",
                "priority": "medium"
            }},
            {{
                "area": "Estudos bíblicos",
                "recommendation": "Outra recomendação estratégica.",
                "reason": "Justificativa da recomendação.",
                "priority": "high"
            }},
            {{
                "area": "WhatsApp",
                "recommendation": "Outra possibilidade prática.",
                "reason": "Justificativa da recomendação.",
                "priority": "low"
            }},
            {{
                "area": "Telefone",
                "recommendation": "Outra possibilidade prática.",
                "reason": "Justificativa da recomendação.",
                "priority": "medium"
            }}
        ],

        "distribution_guidance": {{
            "distribution_strategy": "Orientação sobre a distribuição das horas.",
            "rest_recommendation": "Orientação sobre a possibilidade de descanso.",
            "flexibility_level": "high, medium ou low",
            "workload_guidance": "Orientação sobre equilíbrio e prevenção de sobrecarga.",
            "contingency_guidance": "Orientação para imprevistos."
        }},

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

                temperature=0.5,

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
            'distribution_guidance',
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
                    else (
                        {}
                        if field == 'distribution_guidance'
                        else ''
                    )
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
        # VALIDAÇÃO DAS OPORTUNIDADES
        # ==================================================

        result['opportunities'] = _validate_opportunities(
            result['opportunities']
        )


        # ==================================================
        # VALIDAÇÃO DAS ORIENTAÇÕES DE DISTRIBUIÇÃO
        # ==================================================

        if not isinstance(
            result['distribution_guidance'],
            dict
        ):

            result['distribution_guidance'] = {}

        distribution_guidance = result['distribution_guidance']

        guidance_fields = [
            'distribution_strategy',
            'rest_recommendation',
            'flexibility_level',
            'workload_guidance',
            'contingency_guidance'
        ]

        for field in guidance_fields:

            if not isinstance(
                distribution_guidance.get(field),
                str
            ):

                distribution_guidance[field] = ''

            distribution_guidance[field] = (
                distribution_guidance[field].strip()
            )

        flexibility_level = (
            distribution_guidance.get(
                'flexibility_level',
                ''
            ).lower()
        )

        if flexibility_level not in ['high', 'medium', 'low']:

            distribution_guidance['flexibility_level'] = 'medium'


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

        if len(validated_recommendations) < MIN_RECOMMENDATIONS:

            logger.warning(
                'Quantidade insuficiente de recomendações válidas. '
                'Iniciando geração complementar.'
            )

            additional_recommendations = (
                _generate_missing_recommendations(
                    client,
                    model,
                    analysis_data
                )
            )

            validated_recommendations = (
                _validate_recommendations(
                    validated_recommendations
                    + additional_recommendations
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
            '%s executado com sucesso. '
            'Recomendações candidatas: %s. '
            'Recomendações exibidas: %s. '
            'Oportunidades: %s. '
            'Orientação de distribuição: %s.',
            AGENT_NAME,
            len(validated_recommendations),
            min(
                DISPLAY_RECOMMENDATIONS,
                len(validated_recommendations)
            ),
            len(result['opportunities']),
            bool(result['distribution_guidance'])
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
