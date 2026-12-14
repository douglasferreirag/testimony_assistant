import json
import logging

from django.conf import settings

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


# ==================================================
# CONFIGURAÇÃO DO AGENTE
# ==================================================

AGENT_NAME = "Monthly Hours Distributor"

AGENT_DESCRIPTION = """
Agente especializado na distribuição estratégica
das horas do ministério de pregação.

Transforma as informações do planejamento mensal
em uma distribuição diária de horas equilibrada,
flexível e realista.

Considera horas restantes, dias disponíveis,
situação em relação à meta, orientações estratégicas,
possibilidade de descanso e margem para imprevistos.

Não distribui atividades ministeriais específicas.
Seu foco é exclusivamente a organização das horas.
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
# CONTEXTO DO DISTRIBUIDOR
# ==================================================

DISTRIBUTION_CONTEXT = """

CONTEXTO:

Você é um especialista em organização
e distribuição de horas do ministério de pregação.

Sua responsabilidade é organizar as horas restantes
ao longo dos dias disponíveis no mês.

Você não distribui atividades ministeriais específicas.

Não determina quando o publicador deverá realizar
estudos bíblicos, revisitas, cartas ou outras modalidades.

Essas atividades podem ser consideradas pelo publicador
conforme suas circunstâncias.

Seu trabalho é transformar a necessidade de horas
em uma distribuição diária flexível e realista.

PRINCÍPIOS FUNDAMENTAIS:

1. Respeitar as circunstâncias individuais.

2. Evitar uma distribuição diária uniforme
   quando houver alternativas melhores.

3. Considerar a situação atual das horas.

4. Avaliar a possibilidade de descanso.

5. Evitar sobrecarga.

6. Preservar flexibilidade para imprevistos.

7. Não inventar disponibilidade.

8. Não alterar os indicadores fornecidos pelo Django.

9. Não considerar todos os dias obrigatoriamente
   disponíveis para atividades.

10. Não transformar o planejamento em uma obrigação
    rígida para o publicador.
"""


# ==================================================
# NORMALIZAÇÃO DOS DIAS
# ==================================================

def _validate_schedule(schedule):

    """
    Normaliza os dias planejados.

    Cada registro deve apresentar:

    - day
    - planned_hours
    - strategy

    O campo strategy representa uma orientação
    sobre a distribuição das horas, não uma
    atividade ministerial obrigatória.
    """

    if not isinstance(schedule, list):
        return []

    validated = []

    for item in schedule:

        if not isinstance(item, dict):
            continue

        day = item.get('day', '')

        planned_hours = item.get(
            'planned_hours',
            ''
        )

        strategy = item.get(
            'strategy',
            ''
        )

        if not isinstance(day, str):
            continue

        if not isinstance(planned_hours, str):
            continue

        if not isinstance(strategy, str):
            strategy = ''

        day = day.strip()
        planned_hours = planned_hours.strip()
        strategy = strategy.strip()

        if not day or not planned_hours:
            continue

        validated.append({

            'day': day,

            'planned_hours': planned_hours,

            'strategy': strategy

        })

    return validated


# ==================================================
# NORMALIZAÇÃO DOS DIAS DE DESCANSO
# ==================================================

def _validate_rest_days(rest_days):

    """
    Normaliza os dias recomendados para descanso.

    O descanso não é obrigatório.

    Os dias apresentados devem representar
    sugestões, não compromissos impostos.
    """

    if not isinstance(rest_days, list):
        return []

    validated = []

    for item in rest_days:

        if isinstance(item, str):

            day = item.strip()

            if day:
                validated.append({
                    'day': day,
                    'reason': 'Dia sugerido para descanso.'
                })

            continue

        if not isinstance(item, dict):
            continue

        day = item.get('day', '')

        reason = item.get(
            'reason',
            ''
        )

        if not isinstance(day, str):
            continue

        if not isinstance(reason, str):
            reason = ''

        day = day.strip()
        reason = reason.strip()

        if not day:
            continue

        validated.append({

            'day': day,

            'reason': reason

        })

    return validated


# ==================================================
# NORMALIZAÇÃO DAS RECOMENDAÇÕES
# ==================================================

def _validate_recommendations(recommendations):

    if not isinstance(recommendations, list):
        return []

    validated = []

    for item in recommendations:

        if not isinstance(item, str):
            continue

        item = item.strip()

        if item:
            validated.append(item)

    return validated


# ==================================================
# MONTHLY HOURS DISTRIBUTOR
# ==================================================

def generate_monthly_schedule(analysis_data):

    """
    MONTHLY HOURS DISTRIBUTOR

    Responsabilidades:

    - Distribuir as horas restantes entre os dias.
    - Considerar a situação atual do publicador.
    - Identificar oportunidades de descanso.
    - Variar a quantidade de horas por dia.
    - Preservar margem para imprevistos.
    - Evitar sobrecarga.
    - Considerar as orientações do estrategista.

    Django fornece os indicadores quantitativos.

    Gemini interpreta o contexto e propõe
    uma distribuição diária de horas.

    Não distribui atividades ministeriais específicas.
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

    {DISTRIBUTION_CONTEXT}


    ==================================================
    SUA MISSÃO
    ==================================================

    Transformar as horas restantes em uma distribuição
    diária equilibrada e adaptável.

    Você deve pensar como alguém que está organizando
    sua própria participação no ministério.

    Sua prioridade é encontrar uma distribuição
    que permita avançar em direção à meta mensal
    sem criar uma rotina desnecessariamente rígida.

    Considere as orientações fornecidas pelo
    agente estrategista.

    A distribuição deve refletir a situação real
    apresentada nos dados.


    ==================================================
    1. ANÁLISE DAS HORAS
    ==================================================

    Analise os indicadores fornecidos pelo Django.

    Identifique:

    - Meta mensal.
    - Horas realizadas.
    - Horas restantes.
    - Dias disponíveis.
    - Data inicial do planejamento.
    - Data final do planejamento.
    - Ritmo necessário.
    - Situação atual em relação à meta.

    Utilize os indicadores recebidos.

    Não invente informações.

    Não altere os valores quantitativos.

    Não recalcule os indicadores oficiais.

    Considere se a situação permite uma distribuição
    mais confortável ou se exige maior aproveitamento
    dos dias disponíveis.


    ==================================================
    2. DISTRIBUIÇÃO VARIÁVEL
    ==================================================

    NÃO divida obrigatoriamente as horas igualmente
    entre todos os dias disponíveis.

    A distribuição deve considerar diferentes
    quantidades de horas ao longo do mês.

    Por exemplo:

    - Alguns dias podem receber mais horas.
    - Outros dias podem receber menos horas.
    - Alguns dias podem ficar completamente livres.

    Evite criar uma programação repetitiva
    em que todos os dias possuem exatamente
    a mesma quantidade de horas.

    Procure uma distribuição natural e equilibrada.

    Não concentre uma quantidade excessiva de horas
    em poucos dias.

    Considere a quantidade de horas restantes
    e o tempo disponível para distribuí-las.


    ==================================================
    3. DESCANSO INTELIGENTE
    ==================================================

    O descanso NÃO deve ser automático.

    Sua recomendação dependerá da situação
    apresentada pelo publicador.

    CENÁRIO 1 — SITUAÇÃO CONFORTÁVEL:

    Quando as horas realizadas indicarem que
    o publicador está em uma situação confortável
    em relação à meta:

    - Considere reservar alguns dias para descanso.
    - Evite preencher desnecessariamente todo o calendário.
    - Preserve dias livres para compromissos pessoais.
    - Distribua as horas restantes de maneira confortável.

    CENÁRIO 2 — PEQUENO ATRASO:

    Quando existir um pequeno atraso:

    - Avalie se ainda existe espaço para descanso.
    - Distribua as horas de maneira equilibrada.
    - Evite reservar muitos dias livres.
    - Considere aproveitar melhor os dias disponíveis.

    CENÁRIO 3 — ATRASO SIGNIFICATIVO:

    Quando existir um atraso significativo:

    - Priorize o aproveitamento dos dias disponíveis.
    - Evite reservar vários dias de descanso.
    - Distribua as horas de maneira estratégica.
    - Procure evitar concentrações excessivas.
    - Preserve a possibilidade de pausas quando necessário.

    REGRA UNIVERSAL:

    Não elimine completamente o descanso
    apenas porque existe atraso.

    O planejamento deve respeitar as circunstâncias
    individuais e evitar sobrecarga.

    Não interprete descanso como falta de compromisso.

    Não julgue o publicador.

    Os dias de descanso são sugestões flexíveis,
    não obrigações.


    ==================================================
    4. MARGEM DE FLEXIBILIDADE
    ==================================================

    Sempre que a situação permitir, considere
    deixar alguns dias sem horas programadas.

    Essa margem pode ser utilizada para:

    - Imprevistos.
    - Compromissos pessoais.
    - Alterações na disponibilidade.
    - Recuperação de horas não realizadas.
    - Necessidade de reorganizar a programação.

    A margem de flexibilidade deve ser proporcional
    à situação das horas restantes.

    Quando existir uma situação confortável,
    considere uma margem maior.

    Quando existir atraso significativo,
    considere uma margem menor.

    Não reserve dias livres em quantidade
    que torne a distribuição inviável.

    Não deixe toda a flexibilidade concentrada
    obrigatoriamente nos últimos dias do mês.


    ==================================================
    5. EQUILÍBRIO DA CARGA DIÁRIA
    ==================================================

    Evite:

    - Muitas horas concentradas em um único dia.
    - Distribuições excessivamente rígidas.
    - Repetição desnecessária da mesma quantidade diária.
    - Concentração de horas nos últimos dias.
    - Uma rotina que não considere as circunstâncias.

    Procure:

    - Variar a quantidade de horas.
    - Distribuir melhor a carga.
    - Aproveitar os dias disponíveis.
    - Preservar flexibilidade.
    - Considerar descanso quando possível.

    Não invente limites pessoais de disponibilidade.

    Se houver informações sobre disponibilidade diária,
    respeite-as rigorosamente.


    ==================================================
    6. ORIENTAÇÃO DO ESTRATEGISTA
    ==================================================

    O contexto poderá conter um objeto chamado
    distribution_guidance.

    Ele representa a orientação do agente estrategista.

    Considere especialmente:

    - distribution_strategy.
    - rest_recommendation.
    - flexibility_level.
    - workload_guidance.
    - contingency_guidance.

    Utilize essas orientações como referência.

    Não ignore a situação quantitativa apresentada
    pelo Django.

    Se houver conflito entre uma orientação genérica
    e os indicadores quantitativos, priorize
    a viabilidade da distribuição.

    Não invente informações ausentes.


    ==================================================
    7. ATIVIDADES MINISTERIAIS
    ==================================================

    Você NÃO é responsável por distribuir
    atividades ministeriais específicas.

    Não crie uma programação de:

    - Estudos bíblicos.
    - Revisitas.
    - Casa em casa.
    - Cartas.
    - Telefone.
    - Testemunho público.
    - Mensagens de texto.
    - Pregação informal.

    Essas modalidades podem ser utilizadas
    pelo publicador conforme suas possibilidades.

    Sua responsabilidade é exclusivamente
    organizar a quantidade de horas por dia.

    O campo strategy deve explicar a lógica
    da distribuição das horas naquele dia.

    Não transforme esse campo em uma lista
    de atividades obrigatórias.


    ==================================================
    8. PRECISÃO DOS DADOS
    ==================================================

    Os cálculos oficiais pertencem ao Django.

    Não altere:

    - Meta mensal.
    - Horas realizadas.
    - Horas restantes.
    - Dias disponíveis.
    - Datas do planejamento.

    Não invente indicadores.

    Não ultrapasse o período informado.

    Não programe dias indisponíveis.

    A soma das horas planejadas deve corresponder
    às horas restantes recebidas.

    Não utilize valores decimais para representar horas.

    Utilize o formato HH:MM.

    Exemplo:

    01:30 representa uma hora e trinta minutos.

    02:45 representa duas horas e quarenta e cinco minutos.

    10:00 representa dez horas.

    Lembre-se de que o total mensal pode ultrapassar
    24 horas.

    Não interprete o total mensal como horário de relógio.


    ==================================================
    9. AVALIAÇÃO DA DISTRIBUIÇÃO
    ==================================================

    Antes de retornar o resultado, verifique:

    - Se todos os dias estão dentro do período.
    - Se a distribuição é coerente com as horas restantes.
    - Se existe equilíbrio entre os dias.
    - Se o descanso é compatível com a situação.
    - Se existe flexibilidade suficiente.
    - Se a carga diária não está excessivamente concentrada.

    Não declare que a distribuição é exata
    quando não conseguir garantir essa condição.

    Quando os dados forem insuficientes,
    informe a limitação.


    ==================================================
    LIMITES DE RESPONSABILIDADE
    ==================================================

    Você não é responsável pela avaliação final.

    Não crie metas adicionais.

    Não altere a meta mensal recebida.

    Não julgue espiritualidade, motivação
    ou dedicação do publicador.

    Não invente disponibilidade.

    Não distribua atividades específicas.

    Sua responsabilidade é organizar as horas.


    ==================================================
    ESTILO DE COMUNICAÇÃO
    ==================================================

    Utilize linguagem:

    - Profissional.
    - Respeitosa.
    - Positiva.
    - Equilibrada.
    - Objetiva.
    - Encorajadora.

    Evite cobranças.

    Evite julgamentos.

    Não apresente o descanso como recompensa
    por dedicação espiritual.

    O descanso deve ser tratado como uma possibilidade
    de organização da rotina, considerando
    a situação das horas.
    """


    # ==================================================
    # CONTEXTO DO PLANEJAMENTO
    # ==================================================

    user_prompt = f"""

    Analise os dados abaixo e crie uma distribuição
    estratégica das horas restantes do mês.

    DADOS DO PLANEJAMENTO:

    {json.dumps(
        analysis_data,
        ensure_ascii=False,
        indent=4,
        default=str
    )}


    ==================================================
    ORIENTAÇÕES PARA A DISTRIBUIÇÃO
    ==================================================

    Antes de elaborar a distribuição:

    1. Identifique as horas restantes.

    2. Identifique os dias disponíveis.

    3. Analise a situação atual em relação à meta.

    4. Observe a orientação do agente estrategista.

    5. Avalie a possibilidade de descanso.

    6. Determine um nível adequado de flexibilidade.

    7. Distribua as horas de maneira variável.

    8. Evite sobrecarga.

    9. Preserve espaço para imprevistos quando possível.

    10. Verifique a coerência da distribuição.


    ==================================================
    REGRA PARA OS DIAS DE DESCANSO
    ==================================================

    Os dias de descanso devem ser apresentados
    separadamente dos dias com horas planejadas.

    Não é necessário recomendar descanso
    quando a situação não permitir.

    Não invente datas.

    Não utilize dias fora do período informado.

    Não considere automaticamente todos os dias
    sem horas como dias de descanso.

    Diferencie:

    - Dia de descanso recomendado.
    - Dia sem programação.
    - Dia indisponível, quando informado.


    ==================================================
    ESTRUTURA ESPERADA
    ==================================================

    Retorne exclusivamente o seguinte JSON:

    {{
        "status": "success",

        "schedule_summary": "Resumo da distribuição das horas.",

        "total_hours_remaining": "18:00",

        "total_days_available": 9,

        "total_work_days": 7,

        "total_rest_days": 2,

        "daily_average": "02:34",

        "distribution_strategy": "Explicação da estratégia utilizada.",

        "rest_assessment": {{
            "rest_recommended": true,
            "reason": "Justificativa da possibilidade de descanso.",
            "flexibility_level": "high"
        }},

        "schedule": [
            {{
                "day": "2026-12-09",
                "planned_hours": "03:00",
                "strategy": "Distribuição de uma carga maior neste dia."
            }},
            {{
                "day": "2026-12-10",
                "planned_hours": "01:30",
                "strategy": "Distribuição de uma carga menor para equilibrar o planejamento."
            }}
        ],

        "rest_days": [
            {{
                "day": "2026-12-11",
                "reason": "Dia sugerido para descanso, considerando a situação das horas."
            }}
        ],

        "flexibility": {{
            "level": "high",
            "description": "Explicação da margem de flexibilidade.",
            "buffer_guidance": "Orientação para lidar com imprevistos."
        }},

        "recommendations": [
            "Recomendação para manter a distribuição equilibrada."
        ],

        "final_message": "Mensagem positiva e encorajadora."
    }}

    ==================================================
    REGRAS FINAIS
    ==================================================

    1. Retorne todos os campos.

    2. Utilize datas no formato YYYY-MM-DD.

    3. Utilize horas no formato HH:MM.

    4. Não invente datas ou disponibilidade.

    5. Não altere os indicadores recebidos.

    6. Não distribua atividades específicas.

    7. Não recomende descanso automaticamente.

    8. Não crie uma distribuição excessivamente rígida.

    9. Não concentre horas excessivas em poucos dias.

    10. Retorne somente JSON válido.
    """


    # ==================================================
    # EXECUÇÃO DO AGENTE
    # ==================================================

    try:

        response = client.models.generate_content(

            model=model,

            contents=user_prompt,

            config=types.GenerateContentConfig(

                system_instruction=system_instruction,

                response_mime_type='application/json',

                temperature=0.3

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
        # VALIDAÇÃO DOS CAMPOS PRINCIPAIS
        # ==================================================

        required_fields = [
            'status',
            'schedule_summary',
            'total_hours_remaining',
            'total_days_available',
            'total_work_days',
            'total_rest_days',
            'daily_average',
            'distribution_strategy',
            'rest_assessment',
            'schedule',
            'rest_days',
            'flexibility',
            'recommendations',
            'final_message'
        ]

        for field in required_fields:

            if field not in result:

                if field in [
                    'schedule',
                    'rest_days',
                    'recommendations'
                ]:

                    result[field] = []

                elif field in [
                    'rest_assessment',
                    'flexibility'
                ]:

                    result[field] = {}

                else:

                    result[field] = ''


        # ==================================================
        # VALIDAÇÃO DO STATUS
        # ==================================================

        if result['status'] not in [
            'success',
            'partial',
            'error'
        ]:

            result['status'] = 'partial'


        # ==================================================
        # VALIDAÇÃO DA PROGRAMAÇÃO
        # ==================================================

        result['schedule'] = _validate_schedule(
            result['schedule']
        )


        # ==================================================
        # VALIDAÇÃO DOS DIAS DE DESCANSO
        # ==================================================

        result['rest_days'] = _validate_rest_days(
            result['rest_days']
        )


        # ==================================================
        # VALIDAÇÃO DAS RECOMENDAÇÕES
        # ==================================================

        result['recommendations'] = _validate_recommendations(
            result['recommendations']
        )


        # ==================================================
        # VALIDAÇÃO DA AVALIAÇÃO DE DESCANSO
        # ==================================================

        if not isinstance(
            result['rest_assessment'],
            dict
        ):

            result['rest_assessment'] = {}

        rest_assessment = result['rest_assessment']

        rest_assessment.setdefault(
            'rest_recommended',
            bool(result['rest_days'])
        )

        rest_assessment.setdefault(
            'reason',
            ''
        )

        rest_assessment.setdefault(
            'flexibility_level',
            'medium'
        )

        if not isinstance(
            rest_assessment['rest_recommended'],
            bool
        ):

            rest_assessment['rest_recommended'] = bool(
                result['rest_days']
            )

        if not isinstance(
            rest_assessment['reason'],
            str
        ):

            rest_assessment['reason'] = ''

        if not isinstance(
            rest_assessment['flexibility_level'],
            str
        ):

            rest_assessment['flexibility_level'] = 'medium'

        rest_assessment['flexibility_level'] = (
            rest_assessment['flexibility_level'].lower()
        )

        if rest_assessment['flexibility_level'] not in [
            'high',
            'medium',
            'low'
        ]:

            rest_assessment['flexibility_level'] = 'medium'


        # ==================================================
        # VALIDAÇÃO DA FLEXIBILIDADE
        # ==================================================

        if not isinstance(
            result['flexibility'],
            dict
        ):

            result['flexibility'] = {}

        flexibility = result['flexibility']

        flexibility.setdefault('level', 'medium')
        flexibility.setdefault('description', '')
        flexibility.setdefault('buffer_guidance', '')

        if flexibility['level'] not in [
            'high',
            'medium',
            'low'
        ]:

            flexibility['level'] = 'medium'

        for field in [
            'description',
            'buffer_guidance'
        ]:

            if not isinstance(flexibility[field], str):
                flexibility[field] = ''


        # ==================================================
        # LOG
        # ==================================================

        logger.info(
            '%s executado com sucesso. '
            'Dias planejados: %s. '
            'Dias de descanso sugeridos: %s. '
            'Nível de flexibilidade: %s.',
            AGENT_NAME,
            len(result['schedule']),
            len(result['rest_days']),
            flexibility['level']
        )

        return result


    except Exception as error:

        logger.exception(
            'Erro ao executar %s.',
            AGENT_NAME
        )

        raise RuntimeError(
            f'Erro ao gerar distribuição mensal de horas: {error}'
        ) from error