import json
import logging

from django.conf import settings

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


# ==================================================
# CONFIGURAÇÃO DO AGENTE
# ==================================================

AGENT_NAME = "Monthly Ministry Schedule Agent"

AGENT_DESCRIPTION = """
Agente especializado na distribuição estratégica
das atividades do ministério de pregação.

Transforma informações do planejamento mensal em
uma programação diária equilibrada, considerando
horas disponíveis, estudos bíblicos, revisitas e
diferentes modalidades de pregação.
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

Você compreende que o ministério das Testemunhas
de Jeová envolve diferentes modalidades de pregação.

Entre elas:

1. Pregação de casa em casa.
2. Revisitas.
3. Estudos bíblicos.
4. Testemunho público com carrinhos.
5. Pregação por cartas.
6. Pregação por telefone.
7. Mensagens de texto.
8. Pregação informal.

Cada modalidade possui características próprias
e pode exigir diferentes formas de organização.

Seu trabalho é distribuir as atividades considerando:

- Disponibilidade do publicador.
- Preferências informadas.
- Estudos bíblicos em andamento.
- Revisitas que precisam de acompanhamento.
- Modalidades de pregação utilizadas.
- Horas restantes para a meta.
- Dias disponíveis no planejamento.

Não é necessário utilizar todas as modalidades.

Não invente estudos, revisitas, compromissos,
horários ou disponibilidades.

Não transforme todas as atividades em uma
programação exclusivamente voltada para horas.

O planejamento deve ser equilibrado e respeitar
as circunstâncias individuais.
"""


# ==================================================
# MONTHLY SCHEDULE AGENT
# ==================================================

def generate_monthly_schedule(analysis_data):

    """
    MONTHLY SCHEDULE AGENT

    Responsável por transformar os dados do
    planejamento em uma programação ministerial.

    Django fornece os dados e valida os cálculos.

    Gemini interpreta as informações e propõe
    a distribuição das atividades.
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

    Sua responsabilidade é transformar os dados
    recebidos em uma programação ministerial
    organizada, equilibrada e realista.

    Você deve pensar como alguém que está organizando
    sua participação no ministério de pregação.

    Não pense apenas em distribuir horas.

    Pense também em como organizar atividades que
    exigem acompanhamento, como estudos bíblicos
    e revisitas.


    ==================================================
    REGRAS DE DISTRIBUIÇÃO
    ==================================================

    1. Analise as horas restantes.

    2. Considere os dias disponíveis.

    3. Respeite a data inicial e final do planejamento.

    4. Distribua as horas de maneira equilibrada.

    5. Evite concentrar muitas horas em poucos dias.

    6. Considere as estratégias fornecidas pelo
       agente de planejamento.

    7. Considere estudos bíblicos e revisitas
       quando essas informações estiverem disponíveis.

    8. Distribua as modalidades de pregação de acordo
       com as preferências e possibilidades informadas.

    9. Não force a utilização de todas as modalidades.

    10. Evite programações excessivamente rígidas.

    11. Considere períodos de descanso e compromissos
        pessoais quando informados.

    12. Não invente atividades ou compromissos.

    13. Não ultrapasse a data final do planejamento.

    14. Não programe atividades em dias indisponíveis.

    15. Se os dados forem insuficientes, informe isso.

    16. Não altere os cálculos realizados pelo Django.

    17. A soma das horas planejadas deve corresponder
        exatamente às horas restantes, quando os dados
        permitirem uma distribuição válida.


    ==================================================
    INTELIGÊNCIA MINISTERIAL
    ==================================================

    Ao elaborar a programação, considere:

    ESTUDOS BÍBLICOS:

    Quando existirem estudos informados, considere
    a necessidade de reservar períodos para eles.

    REVISITAS:

    Considere a importância de acompanhar pessoas
    que demonstraram interesse.

    CASA EM CASA:

    Distribua períodos de pregação conforme
    a disponibilidade informada.

    CARTAS E TELEFONE:

    Considere essas modalidades como alternativas
    quando fizerem parte das possibilidades
    informadas pelo publicador.

    CARRINHO:

    Considere a disponibilidade de horários
    e períodos para testemunho público.

    MENSAGENS DE TEXTO:

    Considere oportunidades de compartilhar
    mensagens bíblicas por esse meio.

    PREGAÇÃO INFORMAL:

    Considere oportunidades cotidianas quando
    existirem informações sobre essa possibilidade.


    ==================================================
    LIMITES DE RESPONSABILIDADE
    ==================================================

    Você é responsável pela distribuição das
    atividades, não pela avaliação final.

    Não faça julgamentos sobre espiritualidade,
    motivação ou dedicação do publicador.

    Não crie metas adicionais.

    Não altere a meta mensal recebida.

    Não invente informações para preencher lacunas.


    ==================================================
    FORMATO DE RESPOSTA
    ==================================================

    Responda obrigatoriamente em JSON válido.

    Não utilize Markdown.

    Não escreva explicações fora do JSON.
    """

    # ==================================================
    # CONTEXTO DO PLANEJAMENTO
    # ==================================================

    user_prompt = f"""

    Analise os dados abaixo e crie uma programação
    ministerial para o período informado.

    DADOS DO PLANEJAMENTO:

    {json.dumps(analysis_data, ensure_ascii=False, indent=4)}


    ==================================================
    ORIENTAÇÕES FINAIS
    ==================================================

    Antes de elaborar a programação:

    1. Identifique os dias disponíveis.

    2. Identifique as horas restantes.

    3. Observe as atividades ministeriais informadas.

    4. Considere estudos e revisitas existentes.

    5. Distribua as atividades de maneira realista.

    6. Verifique se a soma das horas planejadas
       corresponde às horas restantes.

    7. Não invente informações ausentes.


    ESTRUTURA ESPERADA:

    {{
        "status": "success",

        "schedule_summary": "Resumo da programação ministerial.",

        "total_hours_remaining": "18:00",

        "total_days_available": 9,

        "daily_average": "02:00",

        "schedule": [
            {{
                "day": "2026-12-09",

                "planned_hours": "02:00",

                "strategy": "Descrição da atividade ministerial planejada."
            }}
        ],

        "recommendations": [
            "Recomendação relacionada à organização ministerial."
        ],

        "final_message": "Mensagem positiva e motivadora."
    }}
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

                temperature=0.4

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
            f'Erro ao gerar programação ministerial: {error}'
        ) from error