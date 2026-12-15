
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

Interpreta o diagnóstico de desempenho produzido
pelo Monthly Planning Analyst e gera orientações
personalizadas conforme a situação do publicador.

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

MIN_RECOMMENDATIONS = 4
MAX_RECOMMENDATIONS = 6

DISPLAY_RECOMMENDATIONS = 2


# ==================================================
# CONFIGURAÇÃO DAS ESTRATÉGIAS DINÂMICAS
# ==================================================

MIN_CONTINGENCY_STRATEGIES = 5
MAX_CONTINGENCY_STRATEGIES = 8

MIN_PRIORITY_ACTIONS = 5
MAX_PRIORITY_ACTIONS = 8

DISPLAY_CONTINGENCY_STRATEGIES = 3
DISPLAY_PRIORITY_ACTIONS = 3


# ==================================================
# CONFIGURAÇÃO DAS ORIENTAÇÕES DE DESEMPENHO
# ==================================================

MIN_PERFORMANCE_GUIDANCE = 3
MAX_PERFORMANCE_GUIDANCE = 3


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
# NORMALIZAÇÃO DAS ORIENTAÇÕES DE DESEMPENHO
# ==================================================

def _validate_performance_guidance(items):

    """
    Normaliza as orientações personalizadas
    produzidas pelo estrategista.

    Estrutura esperada:

    {
        "title": "Título da orientação",
        "description": "Descrição da orientação",
        "category": "regularidade",
        "icon": "bi-calendar-check"
    }

    Responsabilidades:

    - Validar os campos.
    - Eliminar duplicidades.
    - Garantir exatamente três orientações válidas.
    - Impedir categorias repetidas.
    """

    if not isinstance(items, list):
        return []

    validated = []

    seen_titles = set()
    seen_categories = set()

    allowed_categories = [
        'regularidade',
        'equilibrio',
        'qualidade',
        'organizacao',
        'flexibilidade',
        'acompanhamento',
        'estudos',
        'oportunidades',
        'descanso',
        'planejamento'
    ]

    for item in items:

        if not isinstance(item, dict):
            continue

        title = item.get('title', '')

        description = item.get(
            'description',
            ''
        )

        category = item.get(
            'category',
            ''
        )

        icon = item.get(
            'icon',
            'bi-lightbulb'
        )

        if not isinstance(title, str):
            continue

        if not isinstance(description, str):
            continue

        if not isinstance(category, str):
            continue

        if not isinstance(icon, str):
            continue

        title = title.strip()
        description = description.strip()
        category = category.lower().strip()
        icon = icon.strip()

        if not title or not description:
            continue

        if category not in allowed_categories:
            category = 'planejamento'

        unique_title = title.lower()

        if unique_title in seen_titles:
            continue

        if category in seen_categories:
            continue

        seen_titles.add(unique_title)
        seen_categories.add(category)

        validated.append({

            'title': title,
            'description': description,
            'category': category,
            'icon': icon or 'bi-lightbulb'

        })

        if len(validated) >= MAX_PERFORMANCE_GUIDANCE:
            break

    return validated


# ==================================================
# NORMALIZAÇÃO DAS ESTRATÉGIAS DINÂMICAS
# ==================================================

def _validate_dynamic_cards(items, category):

    """
    Normaliza listas de recomendações destinadas
    aos cards de estratégias e ações prioritárias.
    """

    if not isinstance(items, list):
        return []

    validated = []

    seen = set()

    for item in items:

        if not isinstance(item, dict):
            continue

        title = item.get('title', '')

        description = item.get(
            'description',
            ''
        )

        if not isinstance(title, str):
            continue

        if not isinstance(description, str):
            continue

        title = title.strip()
        description = description.strip()

        if not title or not description:
            continue

        unique_key = (
            title.lower(),
            description.lower()
        )

        if unique_key in seen:
            continue

        seen.add(unique_key)

        validated.append({

            'title': title,
            'description': description

        })

    logger.info(
        '%s: %s itens válidos.',
        category,
        len(validated)
    )

    return validated


# ==================================================
# GERAÇÃO COMPLEMENTAR DE RECOMENDAÇÕES
# ==================================================

def _generate_missing_recommendations(
    client,
    model,
    analysis_data
):

    logger.warning(
        'Solicitando geração complementar de recomendações ministeriais.'
    )

    prompt = f"""

    Você é um consultor estratégico especializado
    na organização do ministério de pregação.

    Identifique recomendações práticas,
    diversificadas e contextualizadas.

    DADOS DO PLANEJAMENTO:

    {json.dumps(
        analysis_data,
        ensure_ascii=False,
        indent=4,
        default=str
    )}

    Considere as oito categorias ministeriais:

    1. Cartas.
    2. Telefone.
    3. Casa em casa.
    4. Mensagens de texto.
    5. WhatsApp.
    6. Estudos bíblicos.
    7. Revistas.
    8. Testemunho de rua.

    Gere entre 4 e 6 recomendações diferentes.

    REGRAS:

    - Não invente estudos bíblicos.
    - Não invente revisitas.
    - Não invente contatos existentes.
    - Não presuma disponibilidade de outras pessoas.
    - Não considere todas as modalidades obrigatórias.
    - Considere as circunstâncias individuais.
    - Evite recomendações genéricas.
    - Não apresente cobranças ou julgamentos.
    - Não transforme recomendações em metas obrigatórias.
    - Não repita orientações com palavras diferentes.

    Cada recomendação deverá conter:

    area:
        Nome da modalidade ou atividade ministerial.

    recommendation:
        Orientação prática e objetiva.

    reason:
        Justificativa da recomendação.

    priority:
        high, medium ou low.

    Retorne exclusivamente JSON:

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
    """

    response = client.models.generate_content(

        model=model,

        contents=prompt,

        config=types.GenerateContentConfig(

            temperature=0.7,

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
# GERAÇÃO COMPLEMENTAR DE CARDS DINÂMICOS
# ==================================================

def _generate_missing_dynamic_cards(
    client,
    model,
    analysis_data,
    category,
    minimum,
    maximum
):

    """
    Gera alternativas adicionais quando o Gemini
    retorna poucas estratégias ou ações prioritárias.
    """

    if category == 'contingency_strategies':

        category_description = """

        ESTRATÉGIAS PARA IMPREVISTOS

        Gere alternativas para situações em que
        acontecimentos inesperados dificultem
        a realização das atividades planejadas.

        Considere:

        - Modalidades flexíveis.
        - Cartas e mensagens.
        - Pequenos intervalos disponíveis.
        - Reorganização da rotina.
        - Alternativas para dias movimentados.
        - Flexibilidade de horários.
        - Participação com outros irmãos, quando possível.

        As sugestões devem ser práticas e diferentes.
        """

    else:

        category_description = """

        AÇÕES PRIORITÁRIAS

        Gere ações que mereçam atenção especial
        durante o planejamento mensal.

        Considere:

        - Regularidade no ministério.
        - Continuidade de estudos bíblicos existentes.
        - Acompanhamento de revisitas informadas.
        - Organização das horas restantes.
        - Aproveitamento das oportunidades identificadas.
        - Equilíbrio entre atividades e descanso.
        - Acompanhamento do progresso mensal.

        As sugestões devem ser práticas e diferentes.
        """

    prompt = f"""

    Você é um consultor estratégico ministerial.

    CONTEXTO DO PLANEJAMENTO:

    {json.dumps(
        analysis_data,
        ensure_ascii=False,
        indent=4,
        default=str
    )}

    {category_description}

    Gere entre {minimum} e {maximum} sugestões candidatas.

    REGRAS:

    - Utilize os dados reais fornecidos.
    - Não invente informações.
    - Não repita sugestões.
    - Não utilize títulos genéricos.
    - Não transforme sugestões em obrigações.
    - Evite cobranças e julgamentos.
    - Considere as circunstâncias individuais.
    - Utilize linguagem positiva e respeitosa.

    Cada sugestão deve conter:

    title:
        Título curto e específico.

    description:
        Descrição prática e contextualizada.

    Retorne exclusivamente JSON:

    {{
        "{category}": [
            {{
                "title": "Título da sugestão",
                "description": "Descrição da sugestão."
            }}
        ]
    }}
    """

    response = client.models.generate_content(

        model=model,

        contents=prompt,

        config=types.GenerateContentConfig(

            temperature=0.8,

            response_mime_type='application/json'

        )

    )

    if not response.text:
        return []

    result = json.loads(response.text)

    if not isinstance(result, dict):
        return []

    return _validate_dynamic_cards(
        result.get(category, []),
        category
    )


# ==================================================
# PLANNING STRATEGIST AGENT
# ==================================================

def generate_monthly_strategy(analysis_data):

    """
    CONSULTOR ESTRATÉGICO MINISTERIAL

    Responsabilidades:

    - Analisar o cenário ministerial.
    - Interpretar o diagnóstico de desempenho.
    - Produzir orientações personalizadas.
    - Identificar oportunidades.
    - Desenvolver estratégias.
    - Gerar recomendações ministeriais diversificadas.
    - Gerar estratégias dinâmicas para imprevistos.
    - Gerar ações prioritárias contextualizadas.
    - Explorar as oito modalidades de pregação.
    - Avaliar a situação das horas.
    - Orientar a distribuição equilibrada das horas.

    Django fornece os dados quantitativos.

    Gemini interpreta as informações e desenvolve
    a estratégia ministerial.

    Não realiza cálculos quantitativos.
    Não distribui horas por dia.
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

    Interpretar o diagnóstico de desempenho
    produzido pelo Monthly Planning Analyst.

    Identificar oportunidades.

    Desenvolver estratégias inteligentes.

    Apresentar recomendações práticas.

    Produzir orientações personalizadas conforme
    a situação real do publicador.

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
    1. INTERPRETAÇÃO DO DIAGNÓSTICO DE DESEMPENHO
    ==================================================

    O Monthly Planning Analyst fornece um diagnóstico
    estruturado dentro do campo:

    performance_assessment.

    Esse campo contém:

    - performance_status.
    - planning_profile.
    - performance_summary.
    - main_positive_aspect.
    - main_attention_point.
    - distribution_review_needed.
    - assessment_confidence.

    Utilize essas informações como referência
    principal para produzir as orientações.

    CLASSIFICAÇÕES DE DESEMPENHO:

    AHEAD:
        O progresso está adiantado em relação
        à referência de planejamento.

    ON_TRACK:
        O progresso está compatível com a referência.

    BEHIND:
        O progresso está abaixo da referência
        e merece acompanhamento.

    INSUFFICIENT_DATA:
        Não existem dados suficientes para avaliar
        o desempenho com segurança.

    PERFIS DE PLANEJAMENTO:

    BALANCED:
        O planejamento apresenta equilíbrio.

    FLEXIBLE:
        Existe margem para manter uma programação
        flexível.

    NEEDS_ADJUSTMENT:
        Existem aspectos que podem exigir ajustes.

    REQUIRES_ATTENTION:
        Existem dificuldades que merecem atenção.

    INSUFFICIENT_DATA:
        Não existem informações suficientes.

    REGRAS:

    - Não ignore o diagnóstico do Analista.
    - Não contradiga sua avaliação sem justificativa.
    - Não refaça os cálculos do Django.
    - Não invente indicadores.
    - Não transforme um pequeno atraso em situação crítica.
    - Não recomende intensificação automática.
    - Não interprete desempenho como medida de espiritualidade.
    - Considere a confiança do diagnóstico.

    Se o diagnóstico apresentar INSUFFICIENT_DATA,
    produza orientações gerais de organização,
    sem afirmar que existe atraso ou adiantamento.


    ==================================================
    2. ORIENTAÇÕES PERSONALIZADAS DE DESEMPENHO
    ==================================================

    Esta é uma das novas responsabilidades do agente.

    Produza EXATAMENTE 3 orientações personalizadas
    com base no diagnóstico do Monthly Planning Analyst.

    As orientações serão apresentadas em cards
    na interface do planejamento mensal.

    OBJETIVO:

    Ajudar o publicador a compreender como pode
    organizar sua participação considerando
    seu desempenho atual.

    PERSONALIZAÇÃO:

    Se o desempenho estiver AHEAD:

    Considere orientações relacionadas a:

    - Manutenção da regularidade.
    - Preservação do equilíbrio.
    - Aproveitamento da flexibilidade.
    - Possibilidade de reservar períodos livres.
    - Continuidade das atividades sem necessidade
      de intensificar a programação.

    Se o desempenho estiver ON_TRACK:

    Considere orientações relacionadas a:

    - Continuidade do ritmo atual.
    - Organização dos períodos disponíveis.
    - Acompanhamento regular do progresso.
    - Qualidade das conversas.
    - Continuidade dos estudos bíblicos.

    Se o desempenho estiver BEHIND:

    Considere orientações relacionadas a:

    - Reorganização gradual dos períodos disponíveis.
    - Identificação de dias mais favoráveis.
    - Distribuição equilibrada das horas restantes.
    - Aproveitamento de oportunidades adicionais.
    - Flexibilidade diante de imprevistos.

    Se o perfil estiver NEEDS_ADJUSTMENT:

    Considere orientações relacionadas a:

    - Revisão da distribuição atual.
    - Identificação de períodos pouco aproveitados.
    - Adaptação das atividades à disponibilidade.
    - Organização de períodos de acompanhamento.

    Se o perfil estiver FLEXIBLE:

    Considere orientações relacionadas a:

    - Aproveitamento da flexibilidade.
    - Preservação de períodos livres.
    - Manutenção de uma programação confortável.

    Se o diagnóstico for INSUFFICIENT_DATA:

    Produza orientações neutras sobre organização,
    acompanhamento e equilíbrio.

    REGRAS FUNDAMENTAIS:

    1. As três orientações devem ser diferentes.

    2. Não repita a mesma ideia utilizando
       palavras diferentes.

    3. Não utilize sempre as mesmas recomendações
       em todas as gerações.

    4. Considere o desempenho real.

    5. Valorize os aspectos positivos identificados.

    6. Não apresente cobranças.

    7. Não faça julgamentos pessoais.

    8. Não recomende aumentar horas automaticamente.

    9. Não recomende descanso automaticamente
       sem considerar o contexto.

    10. Não apresente metas adicionais.

    11. Não invente estudos bíblicos ou revisitas.

    12. Utilize linguagem acolhedora e construtiva.

    13. Cada orientação deve apresentar uma ação
        ou consideração prática.

    CATEGORIAS PERMITIDAS:

    - regularidade
    - equilibrio
    - qualidade
    - organizacao
    - flexibilidade
    - acompanhamento
    - estudos
    - oportunidades
    - descanso
    - planejamento

    ÍCONES BOOTSTRAP PERMITIDOS COMO REFERÊNCIA:

    - bi-calendar-check
    - bi-heart
    - bi-book
    - bi-clock
    - bi-arrow-repeat
    - bi-calendar-range
    - bi-lightbulb
    - bi-chat-dots
    - bi-compass
    - bi-calendar2-check

    Escolha um ícone coerente com cada orientação.

    Cada orientação deverá conter:

    title:
        Título curto e objetivo.

    description:
        Explicação prática e personalizada.

    category:
        Categoria da orientação.

    icon:
        Classe de ícone Bootstrap Icons.


    ==================================================
    3. ANÁLISE DA SITUAÇÃO ATUAL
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


    ==================================================
    4. ESTUDOS BÍBLICOS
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
    5. REVISITAS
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
    6. OPORTUNIDADES MINISTERIAIS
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
    7. APROVEITAMENTO DE HORÁRIOS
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
    8. DISTRIBUIÇÃO ESTRATÉGICA DE HORAS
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
    9. FLEXIBILIDADE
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
    10. CUMPRIMENTO DA META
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
    11. RECOMENDAÇÕES MINISTERIAIS
    ==================================================

    Gere entre 4 e 6 recomendações ministeriais
    candidatas, quando existirem possibilidades
    razoáveis no cenário apresentado.

    O SISTEMA EXIBIRÁ EXATAMENTE DUAS
    RECOMENDAÇÕES POR ESTRATÉGIA GERADA.

    A seleção será realizada aleatoriamente
    pela aplicação Django.

    Portanto, forneça alternativas diversificadas.

    NÃO selecione as duas recomendações que
    serão exibidas.

    Cada recomendação deverá conter:

    - area: modalidade ou atividade ministerial.
    - recommendation: ação prática sugerida.
    - reason: justificativa da recomendação.
    - priority: nível de prioridade.

    Utilize:

    HIGH: atenção prioritária.
    MEDIUM: melhoria importante.
    LOW: oportunidade complementar.

    Não repita recomendações.

    Não gere várias recomendações praticamente iguais.

    Procure variar as categorias e abordagens.

    Não recomende atividades incompatíveis
    com o contexto apresentado.

    Não transforme recomendações em obrigações.

    Não utilize linguagem de cobrança.


    ==================================================
    12. ESTRATÉGIAS PARA IMPREVISTOS
    ==================================================

    Gere entre 5 e 8 estratégias candidatas.

    Essas estratégias serão utilizadas em cards
    independentes na interface.

    O sistema selecionará aleatoriamente
    até 3 estratégias para exibição.

    OBJETIVO:

    Apresentar alternativas práticas para situações
    inesperadas que possam interferir na rotina.

    Considere possibilidades como:

    - Utilização de modalidades flexíveis.
    - Cartas.
    - Mensagens de texto.
    - Telefone.
    - Aproveitamento de pequenos intervalos.
    - Reorganização dos períodos disponíveis.
    - Alternativas para dias movimentados.
    - Flexibilidade de horários.
    - Participação com outros irmãos, quando possível.

    REGRAS:

    1. Cada estratégia deve abordar uma situação
       ou alternativa diferente.

    2. Não repita a mesma ideia com títulos diferentes.

    3. Considere o contexto real apresentado.

    4. Não presuma que o publicador possui
       contatos ou estudantes não informados.

    5. Não apresente atividades como obrigatórias.

    6. Evite recomendações genéricas.

    7. Utilize títulos curtos e objetivos.

    8. A descrição deve explicar como aplicar
       aquela estratégia na prática.

    9. Varie as abordagens entre diferentes gerações.

    10. Não invente imprevistos específicos.


    ==================================================
    13. AÇÕES PRIORITÁRIAS
    ==================================================

    Gere entre 5 e 8 ações prioritárias candidatas.

    O sistema selecionará aleatoriamente
    até 3 ações para exibição.

    OBJETIVO:

    Identificar atitudes que merecem atenção
    durante o planejamento mensal.

    Considere:

    - Regularidade no ministério.
    - Continuidade dos estudos bíblicos existentes.
    - Acompanhamento de revisitas informadas.
    - Organização das horas restantes.
    - Aproveitamento das oportunidades identificadas.
    - Equilíbrio entre atividades e descanso.
    - Acompanhamento do progresso mensal.
    - Exploração de modalidades adequadas ao contexto.

    REGRAS:

    1. Priorize ações realmente pertinentes
       à situação apresentada.

    2. Não invente estudos ou revisitas.

    3. Não recomende retomar a regularidade
       quando os dados indicarem participação regular.

    4. Não recomende recuperar horas quando
       não houver atraso ou necessidade disso.

    5. Não repita a mesma orientação.

    6. Não transforme prioridades em obrigações.

    7. Não utilize linguagem de cobrança.

    8. Evite recomendações genéricas.

    9. Varie as ações entre diferentes gerações.

    10. Considere o equilíbrio ministerial.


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

    14. Produza três orientações personalizadas
        com base no diagnóstico de desempenho.

    15. Apresente uma recomendação final.


    ==================================================
    REGRA PARA ORIENTAÇÕES DE DESEMPENHO
    ==================================================

    O campo performance_guidance deverá conter
    exatamente três orientações.

    Utilize exclusivamente o diagnóstico recebido
    no campo performance_assessment.

    Não invente indicadores.

    Não utilize orientações incompatíveis
    com o desempenho identificado.

    As três orientações deverão abordar
    aspectos diferentes do planejamento.

    Utilize o formato:

    {{
        "title": "Título da orientação",
        "description": "Descrição personalizada.",
        "category": "regularidade",
        "icon": "bi-calendar-check"
    }}


    ==================================================
    REGRA PARA OPORTUNIDADES
    ==================================================

    O campo opportunities deverá apresentar
    oportunidades ministeriais identificadas.

    Utilize o seguinte formato:

    {{
        "area": "Nome da modalidade",
        "description": "Descrição da oportunidade identificada."
    }}

    Não é necessário retornar as oito categorias
    se algumas não forem pertinentes.

    Não apresente oportunidades como atividades
    já existentes sem confirmação.


    ==================================================
    REGRA PARA RECOMENDAÇÕES MINISTERIAIS
    ==================================================

    Gere entre 4 e 6 recomendações candidatas.

    Cada recomendação deverá apresentar:

    - area.
    - recommendation.
    - reason.
    - priority.

    O sistema selecionará duas recomendações.

    Não repita orientações.


    ==================================================
    REGRA PARA ESTRATÉGIAS PARA IMPREVISTOS
    ==================================================

    Gere entre 5 e 8 estratégias candidatas.

    Utilize:

    {{
        "title": "Título da estratégia",
        "description": "Descrição prática."
    }}

    As estratégias devem ser diversificadas,
    contextualizadas e não repetitivas.

    O sistema selecionará até 3 estratégias.


    ==================================================
    REGRA PARA AÇÕES PRIORITÁRIAS
    ==================================================

    Gere entre 5 e 8 ações prioritárias candidatas.

    Utilize:

    {{
        "title": "Título da ação",
        "description": "Descrição prática."
    }}

    As ações devem ser pertinentes ao cenário.

    Não recomende ações que contradigam
    os dados apresentados.

    O sistema selecionará até 3 ações.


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

    Retorne exclusivamente JSON válido:

    {{
        "agent": "Strategic Ministry Consultant",

        "strategy_summary": "Resumo da estratégia ministerial.",

        "strategic_analysis": "Análise geral das oportunidades e circunstâncias.",

        "performance_guidance": [
            {{
                "title": "Mantenha a regularidade",
                "description": "Continue distribuindo sua participação ao longo do mês.",
                "category": "regularidade",
                "icon": "bi-calendar-check"
            }},
            {{
                "title": "Preserve o equilíbrio",
                "description": "Aproveite a flexibilidade para manter uma programação confortável.",
                "category": "equilibrio",
                "icon": "bi-heart"
            }},
            {{
                "title": "Valorize a qualidade",
                "description": "Continue dando atenção às conversas e aos estudos bíblicos.",
                "category": "qualidade",
                "icon": "bi-book"
            }}
        ],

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
            {{
                "title": "Flexibilidade na rotina",
                "description": "Alternativa prática para situações inesperadas."
            }}
        ],

        "priority_actions": [
            {{
                "title": "Acompanhamento dos estudos",
                "description": "Ação prática que merece atenção."
            }}
        ],

        "final_recommendation": "Conclusão estratégica."
    }}

    Retorne todos os campos.

    Respeite as quantidades solicitadas.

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

                temperature=0.8,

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
            'performance_guidance',
            'opportunities',
            'ministry_recommendations',
            'distribution_guidance',
            'contingency_strategies',
            'priority_actions',
            'final_recommendation'
        ]

        list_fields = [
            'performance_guidance',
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
        # VALIDAÇÃO DOS TIPOS
        # ==================================================

        for field in list_fields:

            if not isinstance(result[field], list):

                logger.warning(
                    'Campo %s retornado em formato inválido.',
                    field
                )

                result[field] = []


        # ==================================================
        # VALIDAÇÃO DAS ORIENTAÇÕES DE DESEMPENHO
        # ==================================================

        result['performance_guidance'] = (
            _validate_performance_guidance(
                result['performance_guidance']
            )
        )

        logger.info(
            'Orientações personalizadas válidas: %s.',
            len(result['performance_guidance'])
        )

        if len(result['performance_guidance']) < MIN_PERFORMANCE_GUIDANCE:

            logger.warning(
                'O Gemini retornou menos de três orientações válidas.'
            )


        # ==================================================
        # VALIDAÇÃO DAS OPORTUNIDADES
        # ==================================================

        result['opportunities'] = _validate_opportunities(
            result['opportunities']
        )


        # ==================================================
        # VALIDAÇÃO DA ORIENTAÇÃO DE DISTRIBUIÇÃO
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
        # VALIDAÇÃO DAS RECOMENDAÇÕES MINISTERIAIS
        # ==================================================

        validated_recommendations = _validate_recommendations(
            result['ministry_recommendations']
        )

        logger.info(
            'Gemini retornou %s recomendações ministeriais válidas.',
            len(validated_recommendations)
        )


        # ==================================================
        # COMPLEMENTAÇÃO DAS RECOMENDAÇÕES MINISTERIAIS
        # ==================================================

        if len(validated_recommendations) < MIN_RECOMMENDATIONS:

            logger.warning(
                'Quantidade insuficiente de recomendações ministeriais.'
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

        result['ministry_recommendations'] = (
            validated_recommendations[:MAX_RECOMMENDATIONS]
        )


        # ==================================================
        # VALIDAÇÃO DAS ESTRATÉGIAS PARA IMPREVISTOS
        # ==================================================

        validated_contingency = _validate_dynamic_cards(
            result['contingency_strategies'],
            'Estratégias para imprevistos'
        )

        if len(validated_contingency) < MIN_CONTINGENCY_STRATEGIES:

            logger.warning(
                'Quantidade insuficiente de estratégias para imprevistos.'
            )

            additional_contingency = (
                _generate_missing_dynamic_cards(
                    client,
                    model,
                    analysis_data,
                    'contingency_strategies',
                    MIN_CONTINGENCY_STRATEGIES,
                    MAX_CONTINGENCY_STRATEGIES
                )
            )

            validated_contingency = _validate_dynamic_cards(
                validated_contingency + additional_contingency,
                'Estratégias para imprevistos'
            )

        result['contingency_strategies'] = (
            validated_contingency[:MAX_CONTINGENCY_STRATEGIES]
        )


        # ==================================================
        # VALIDAÇÃO DAS AÇÕES PRIORITÁRIAS
        # ==================================================

        validated_priority = _validate_dynamic_cards(
            result['priority_actions'],
            'Ações prioritárias'
        )

        if len(validated_priority) < MIN_PRIORITY_ACTIONS:

            logger.warning(
                'Quantidade insuficiente de ações prioritárias.'
            )

            additional_priority = (
                _generate_missing_dynamic_cards(
                    client,
                    model,
                    analysis_data,
                    'priority_actions',
                    MIN_PRIORITY_ACTIONS,
                    MAX_PRIORITY_ACTIONS
                )
            )

            validated_priority = _validate_dynamic_cards(
                validated_priority + additional_priority,
                'Ações prioritárias'
            )

        result['priority_actions'] = (
            validated_priority[:MAX_PRIORITY_ACTIONS]
        )


        # ==================================================
        # RESULTADO FINAL
        # ==================================================

        logger.info(
            '%s executado com sucesso. '
            'Orientações: %s. '
            'Recomendações: %s. '
            'Estratégias para imprevistos: %s. '
            'Ações prioritárias: %s. '
            'Oportunidades: %s.',
            AGENT_NAME,
            len(result['performance_guidance']),
            len(result['ministry_recommendations']),
            len(result['contingency_strategies']),
            len(result['priority_actions']),
            len(result['opportunities'])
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
