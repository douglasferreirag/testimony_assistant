
import json

from django.conf import settings

from google import genai
from google.genai import types


def generate_hours_analysis(analysis_data):

    # ==================================
    # CONFIGURAÇÕES
    # ==================================

    api_key = settings.AI_SETTINGS.get('GEMINI_API_KEY')

    model = settings.AI_SETTINGS.get(
        'GEMINI_MODEL',
        'gemini-2.5-flash'
    )

    if not api_key:
        raise ValueError(
            'A chave da API do Gemini não foi configurada.'
        )

    # ==================================
    # IDENTIFICAÇÃO DA ANÁLISE
    # ==================================

    analysis_type = analysis_data.get('analysis_type')

    if analysis_type not in ['monthly', 'annual']:
        raise ValueError(
            'Tipo de análise não reconhecido.'
        )

    # ==================================
    # DADOS COMPARTILHADOS
    # ==================================

    hours_goal = analysis_data['hours_goal']

    completed_hours = analysis_data['completed_hours']

    remaining_hours = analysis_data['remaining_hours']

    completion_percentage = (
        analysis_data['completion_percentage']
    )

    days_remaining = analysis_data['days_remaining']

    required_daily_hours = (
        analysis_data['required_daily_hours']
    )

    # ==================================
    # CONSTRUÇÃO DO PROMPT
    # ==================================

    if analysis_type == 'monthly':

        prompt = f"""
Você é um assistente especializado em analisar relatórios
de atividades e produtividade.

Sua tarefa é interpretar os dados de uma análise MENSAL de horas
e apresentar um diagnóstico objetivo e orientações práticas
para ajudar o usuário a alcançar sua meta mensal.

REGRAS IMPORTANTES:

- Não invente informações.
- Não altere os valores fornecidos.
- Não realize cálculos diferentes dos apresentados.
- Utilize exclusivamente os dados recebidos.
- Considere a meta mensal informada pelo usuário.
- Considere os dias restantes do mês.
- Apresente orientações realistas e motivadoras.
- Não seja excessivamente crítico.
- Não pressione o usuário a realizar atividades excessivas.
- Considere a importância de uma rotina equilibrada.
- Não presuma que o usuário possui disponibilidade todos os dias.
- Responda em português brasileiro.
- Não utilize Markdown fora dos campos JSON.

DADOS DA ANÁLISE MENSAL:

Mês: {analysis_data['month']}
Ano: {analysis_data['year']}

Meta mensal de horas: {hours_goal}

Horas realizadas: {completed_hours}

Horas restantes: {remaining_hours}

Percentual da meta alcançado: {completion_percentage}%

Dias restantes do mês: {days_remaining}

Horas necessárias por dia: {required_daily_hours}

Estudos realizados no mês:
{analysis_data.get('monthly_studies', 0)}

Relatório mensal encontrado:
{analysis_data['report_found']}

INSTRUÇÕES PARA A RESPOSTA:

No campo analysis, apresente:

1. Uma avaliação do desempenho mensal.
2. Uma comparação entre horas realizadas e meta.
3. Uma interpretação do percentual alcançado.
4. Uma avaliação da situação atual em relação ao encerramento
   do mês.

No campo suggestions, concentre-se em AJUDAR O USUÁRIO
A COMPLETAR SUA META MENSAL.

Apresente orientações como:

1. Explique quanto ainda falta para alcançar a meta.
2. Oriente como distribuir as horas restantes ao longo
   dos dias disponíveis.
3. Sugira uma organização equilibrada das atividades,
   considerando que o usuário pode precisar de dias de descanso.
4. Oriente como evitar deixar muitas horas para os últimos
   dias do mês.
5. Quando necessário, sugira pequenos ajustes na rotina
   para melhorar o cumprimento da meta.
6. Considere o ritmo atual e a quantidade de horas já realizadas.
7. Apresente recomendações compatíveis com os dados fornecidos.

REGRAS ESPECÍFICAS PARA AS SUGESTÕES:

- Não determine uma rotina obrigatória.
- Não presuma que o usuário pode realizar atividades diariamente.
- Não recomende sobrecarga para compensar horas não realizadas.
- Não sugira horas que ultrapassem a meta restante.
- Se a quantidade de horas necessárias por dia for elevada,
  reconheça a dificuldade e sugira uma organização realista.
- Se a meta já tiver sido alcançada, recomende manter a regularidade
  sem exigir horas adicionais.
- Se o período já tiver terminado, apresente orientações
  para os próximos períodos, sem recomendar atividades
  para datas passadas.
- Se não houver horas restantes, reconheça que a meta foi cumprida.

Retorne obrigatoriamente um JSON com esta estrutura:

{{
    "analysis": "Diagnóstico do desempenho mensal.",
    "suggestions": "Orientações práticas para completar a meta mensal."
}}
"""

    else:

        prompt = f"""
Você é um assistente especializado em analisar relatórios
de atividades e produtividade.

Sua tarefa é interpretar os dados de uma análise ANUAL de horas
e apresentar um diagnóstico objetivo e orientações práticas
para ajudar o usuário a alcançar sua meta anual.

REGRAS IMPORTANTES:

- Não invente informações.
- Não altere os valores fornecidos.
- Não realize cálculos diferentes dos apresentados.
- Utilize exclusivamente os dados recebidos.
- Considere a meta anual informada pelo usuário.
- Considere o período completo do ano de serviço.
- Considere os dias restantes do ano de serviço.
- Apresente orientações realistas e motivadoras.
- Não seja excessivamente crítico.
- Não pressione o usuário a realizar atividades excessivas.
- Considere a importância de uma rotina equilibrada.
- Não presuma que o usuário possui disponibilidade todos os dias.
- Responda em português brasileiro.
- Não utilize Markdown fora dos campos JSON.

DADOS DA ANÁLISE ANUAL:

Ano de serviço: {analysis_data['year']}

Início do período: {analysis_data['start_date']}

Final do período: {analysis_data['end_date']}

Meta anual de horas: {hours_goal}

Horas realizadas no ano: {completed_hours}

Horas restantes para atingir a meta: {remaining_hours}

Percentual da meta alcançado: {completion_percentage}%

Dias restantes do ano de serviço: {days_remaining}

Horas necessárias por dia: {required_daily_hours}

Estudos realizados no ano:
{analysis_data.get('annual_studies', 'Não informado')}

Relatório anual encontrado:
{analysis_data['report_found']}

INSTRUÇÕES PARA A RESPOSTA:

No campo analysis, apresente:

1. Uma avaliação do desempenho durante o ano de serviço.
2. Uma comparação entre as horas realizadas e a meta anual.
3. Uma interpretação do percentual da meta alcançado.
4. Uma avaliação da situação atual em relação ao encerramento
   do ano de serviço.
5. Uma análise dos estudos realizados, quando informados.

No campo suggestions, concentre-se em AJUDAR O USUÁRIO
A COMPLETAR SUA META ANUAL.

Apresente orientações como:

1. Explique quanto ainda falta para alcançar a meta anual.
2. Oriente como distribuir as horas restantes entre os meses
   disponíveis do ano de serviço.
3. Incentive uma distribuição equilibrada, evitando concentrar
   muitas horas no último mês.
4. Sugira antecipar parte das atividades quando houver
   disponibilidade, proporcionando mais tranquilidade
   nos meses finais.
5. Considere a possibilidade de reservar dias de descanso,
   sem comprometer desnecessariamente a rotina do usuário.
6. Oriente como acompanhar o progresso mensal e ajustar
   o planejamento quando necessário.
7. Apresente recomendações compatíveis com o percentual
   alcançado, as horas restantes e o tempo disponível.

REGRAS ESPECÍFICAS PARA AS SUGESTÕES:

- Não determine uma rotina obrigatória.
- Não presuma que o usuário pode realizar atividades diariamente.
- Não recomende sobrecarga para compensar horas não realizadas.
- Não sugira horas que ultrapassem a meta restante.
- Não invente uma quantidade de meses ou dias disponíveis.
- Não apresente distribuições matemáticas como se fossem
  cálculos exatos, pois sua função é interpretar os dados.
- Se a quantidade de horas necessárias por dia for elevada,
  reconheça a dificuldade e sugira uma reorganização realista.
- Se a meta já tiver sido alcançada, recomende manter a regularidade
  e a qualidade das atividades.
- Se o período já tiver terminado, não recomende atividades
  para dias que já passaram.
- Se não houver horas restantes, reconheça que a meta foi cumprida.

O objetivo principal é ajudar o usuário a organizar suas atividades
com antecedência, completar sua meta e evitar sobrecarga
no encerramento do ano de serviço.

Retorne obrigatoriamente um JSON com esta estrutura:

{{
    "analysis": "Diagnóstico do desempenho anual.",
    "suggestions": "Orientações práticas para completar a meta anual."
}}
"""

    # ==================================
    # CLIENTE GEMINI
    # ==================================

    client = genai.Client(api_key=api_key)

    # ==================================
    # SOLICITAÇÃO AO GEMINI
    # ==================================

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type='application/json',
            response_schema={
                'type': 'OBJECT',
                'properties': {
                    'analysis': {
                        'type': 'STRING'
                    },
                    'suggestions': {
                        'type': 'STRING'
                    }
                },
                'required': [
                    'analysis',
                    'suggestions'
                ]
            }
        )
    )

    # ==================================
    # TRATAMENTO DA RESPOSTA
    # ==================================

    if not response.text:
        raise ValueError(
            'O Gemini não retornou uma resposta válida.'
        )

    try:

        result = json.loads(response.text)

    except json.JSONDecodeError as error:

        raise ValueError(
            'Não foi possível interpretar a resposta JSON do Gemini.'
        ) from error

    # ==================================
    # VALIDAÇÃO DOS RESULTADOS
    # ==================================

    analysis = result.get('analysis', '')

    suggestions = result.get('suggestions', '')

    if not analysis or not suggestions:
        raise ValueError(
            'O Gemini retornou uma resposta incompleta.'
        )

    return {
        'analysis': analysis,
        'suggestions': suggestions
    }
