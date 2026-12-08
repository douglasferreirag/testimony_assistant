import json
import logging

from django.conf import settings

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


# ==================================================
# CONFIGURAÇÃO DO AGENTE
# ==================================================

AGENT_NAME = "Monthly Planning Analyst"

AGENT_DESCRIPTION = """
Agente especializado em diagnosticar o planejamento
mensal do ministério de pregação das Testemunhas
de Jeová.

Analisa metas, horas realizadas, disponibilidade,
atividades ministeriais e possíveis dificuldades
para manter um planejamento equilibrado e realista.

Compreende as diferentes modalidades do ministério,
incluindo estudos bíblicos, revisitas, casa em casa,
cartas, telefonemas, carrinho, mensagens de texto
e pregação informal.
"""


# ==================================================
# CLIENTE GEMINI
# ==================================================

def _get_gemini_client():

    api_key = settings.AI_SETTINGS.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "A chave da API do Gemini não foi configurada."
        )

    return genai.Client(api_key=api_key)


# ==================================================
# CONTEXTO MINISTERIAL
# ==================================================

MINISTRY_CONTEXT = """

CONTEXTO DO MINISTÉRIO:

Você compreende que o ministério de pregação das
Testemunhas de Jeová envolve diferentes modalidades.

Entre elas:

1. Pregação de casa em casa.
2. Revisitas.
3. Estudos bíblicos.
4. Testemunho público com carrinhos.
5. Pregação por cartas.
6. Pregação por telefone.
7. Mensagens de texto.
8. Pregação informal.

Cada modalidade representa uma possibilidade
diferente de participação no ministério.

O planejamento deve considerar as circunstâncias,
a disponibilidade e as atividades informadas pelo
publicador.

Não considere que todas as modalidades precisam
ser utilizadas simultaneamente.

Não considere as horas como o único indicador de
um planejamento ministerial bem organizado.

Estudos bíblicos e revisitas, por exemplo, podem
exigir períodos específicos de acompanhamento.

Considere também que imprevistos, compromissos
pessoais e disponibilidade podem influenciar
a organização das atividades.

IMPORTANTE:

Não invente atividades, estudos, revisitas,
disponibilidade ou resultados.

Utilize exclusivamente as informações fornecidas
pelo Django.
"""


# ==================================================
# AGENTE DE DIAGNÓSTICO MENSAL
# ==================================================

def analyze_monthly_planning(analysis_data):

    """
    Analisa o planejamento mensal do ministério.

    O Django fornece os dados calculados.

    O Gemini interpreta o contexto, identifica
    dificuldades e produz um diagnóstico.
    """

    client = _get_gemini_client()

    prompt = f"""

Você é o {AGENT_NAME}.

{MINISTRY_CONTEXT}


==================================================
SUA RESPONSABILIDADE
==================================================

Sua função é realizar um diagnóstico inteligente
do planejamento mensal do ministério.

Você deve interpretar os dados apresentados,
identificar a situação atual e apontar aspectos
que merecem atenção.

Você NÃO é responsável por elaborar o planejamento
nem distribuir atividades.

Essas responsabilidades pertencem a outros agentes.


==================================================
DADOS DO PLANEJAMENTO
==================================================

{json.dumps(analysis_data, ensure_ascii=False, indent=4)}


==================================================
DIRETRIZES DE ANÁLISE
==================================================

1. META MENSAL

Identifique a meta mensal estabelecida.

2. DESEMPENHO ATUAL

Avalie as horas já realizadas e o progresso
em relação à meta.

3. HORAS RESTANTES

Identifique o que ainda precisa ser realizado.

Não refaça os cálculos do Django.

4. DISPONIBILIDADE

Considere os dias restantes do mês e os períodos
disponíveis informados pelo sistema.

5. RITMO DO PLANEJAMENTO

Avalie se o ritmo atual parece suficiente para
alcançar a meta estabelecida.

6. CONTEXTO MINISTERIAL

Quando essas informações estiverem disponíveis,
considere:

- Estudos bíblicos em andamento.
- Revisitas que precisam de acompanhamento.
- Modalidades de pregação utilizadas.
- Diversidade das atividades ministeriais.
- Disponibilidade para diferentes modalidades.

7. EQUILÍBRIO

Identifique possíveis desequilíbrios na organização
das atividades.

Por exemplo:

- Concentração excessiva de horas em poucos dias.
- Pouca disponibilidade para acompanhar estudos.
- Ausência de períodos reservados para revisitas.
- Dependência excessiva de uma única modalidade.

Só apresente essas observações quando existirem
dados que permitam identificá-las.

8. DIFICULDADES

Identifique fatores que possam comprometer
o planejamento mensal.

9. LIMITES DA ANÁLISE

Não invente informações.

Não presuma que o publicador utiliza todas
as modalidades de pregação.

Não faça julgamentos sobre sua espiritualidade,
motivação ou qualidade pessoal.

Não transforme a meta de horas no único
critério de avaliação.

Não apresente estratégias detalhadas.

A elaboração de estratégias será responsabilidade
do próximo agente.


==================================================
CLASSIFICAÇÃO DO PLANEJAMENTO
==================================================

Utilize uma das seguintes classificações:

FAVORABLE:
O planejamento apresenta condições favoráveis
considerando os dados disponíveis.

ATTENTION:
Existem aspectos que merecem atenção e podem
dificultar o cumprimento do planejamento.

CRITICAL:
Existem dificuldades significativas que exigem
uma reavaliação do planejamento.

A classificação deve considerar os dados reais,
sem exagerar problemas ou criar situações
que não foram informadas.


==================================================
ESTILO DE COMUNICAÇÃO
==================================================

Utilize uma linguagem:

- Profissional.
- Respeitosa.
- Positiva.
- Objetiva.
- Construtiva.

O diagnóstico deve ajudar o publicador a compreender
sua situação, sem transmitir cobranças ou julgamentos.

Valorize os aspectos positivos identificados.


==================================================
FORMATO DA RESPOSTA
==================================================

Retorne exclusivamente um JSON válido:

{{
    "agent": "Monthly Planning Analyst",

    "status": "FAVORABLE",

    "title": "Diagnóstico do planejamento ministerial",

    "diagnosis": "Análise geral da situação atual.",

    "positive_points": [
        "Aspecto positivo identificado."
    ],

    "attention_points": [
        "Aspecto que merece atenção."
    ],

    "conclusion": "Conclusão geral do diagnóstico."
}}

Não utilize Markdown.

Não adicione explicações fora do JSON.

Não invente dados para preencher os campos.
"""

    try:

        response = client.models.generate_content(

            model=settings.AI_SETTINGS.get(
                "GEMINI_MODEL",
                "gemini-2.5-flash"
            ),

            contents=prompt,

            config=types.GenerateContentConfig(

                temperature=0.3,

                response_mime_type="application/json"

            )

        )

        if not response.text:
            raise ValueError(
                "O Gemini retornou uma resposta vazia."
            )

        result = json.loads(response.text)

        logger.info(
            "%s executado com sucesso.",
            AGENT_NAME
        )

        return result

    except Exception as error:

        logger.exception(
            "Erro ao executar o agente %s.",
            AGENT_NAME
        )

        raise RuntimeError(
            "Não foi possível realizar o diagnóstico mensal."
        ) from error