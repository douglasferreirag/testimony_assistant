# 📖 Testimony Assistant

### Organização inteligente, planejamento estratégico e inteligência artificial.

Uma aplicação web desenvolvida com Python e Django que combina gerenciamento de informações, análise de indicadores e inteligência artificial generativa para apoiar a organização e o planejamento de atividades ministeriais.

<br>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)

<br>

[Funcionalidades](#-funcionalidades) •
[Arquitetura](#-arquitetura-do-sistema) •
[Tecnologias](#-tecnologias) •
[Instalação](#-instalação)

</div>

---

## 🚀 Sobre o projeto

O **Testimony Assistant** é uma aplicação web desenvolvida para centralizar informações, organizar registros e oferecer recursos inteligentes de planejamento.

O sistema utiliza Python e Django em sua estrutura backend e integra a API do Google Gemini para disponibilizar análises, recomendações e estratégias geradas por inteligência artificial.

Seu principal diferencial está na utilização de agentes especializados, organizados em fluxos coordenados para realizar tarefas distintas dentro dos planejamentos mensal e anual.

A aplicação também conta com um dashboard analítico para acompanhar indicadores, visualizar a evolução das atividades e comparar diferentes períodos.

O projeto foi desenvolvido com foco em modularidade, separação de responsabilidades e aplicação prática de conceitos de Engenharia de Software.

---

## ✨ Funcionalidades

### 📚 Gerenciamento de informações

Centralização dos principais registros utilizados pela aplicação.

- Cadastro e consulta de cartas.
- Gerenciamento de territórios.
- Cadastro de pessoas.
- Registro de conversas.
- Controle de entregas de cartas.
- Gerenciamento de publicações.
- Cadastro de livros, revistas, folhetos e vídeos.
- Registro de estudos bíblicos.
- Histórico de relatórios mensais.

### 📅 Planejamento mensal inteligente

Módulo que utiliza quatro agentes especializados para analisar informações e produzir um planejamento mensal.

**Recursos:**

- Análise das horas realizadas e restantes.
- Diagnóstico do cenário atual.
- Identificação de oportunidades.
- Recomendações estratégicas.
- Distribuição das horas disponíveis.
- Identificação de dias de descanso.
- Orientações de flexibilidade.
- Avaliação do planejamento gerado.

### 📆 Planejamento anual inteligente

Sistema voltado ao acompanhamento e à distribuição de objetivos durante o ano de serviço.

**Recursos:**

- Acompanhamento do progresso anual.
- Cálculo das horas realizadas e restantes.
- Distribuição matemática das horas entre os meses.
- Organização de metas mensais.
- Estratégias geradas por inteligência artificial.
- Avaliação da viabilidade do planejamento.
- Histórico de estratégias anteriores.
- Identificação de abordagens estratégicas distintas.

### 📊 Dashboard — Ministry Vision

Painel analítico desenvolvido para transformar registros em indicadores visuais.

**Recursos:**

- Indicadores gerais.
- Evolução mensal.
- Estatísticas de participação.
- Totalização de horas.
- Acompanhamento de estudos.
- Filtros por período.
- Comparação entre períodos.
- Variação percentual dos indicadores.

---

## 🤖 Inteligência artificial: arquitetura multiagente

Um dos principais diferenciais técnicos do Testimony Assistant é sua arquitetura baseada em agentes especializados.

Em vez de concentrar todo o processamento em uma única chamada à inteligência artificial, o sistema divide o planejamento em etapas com responsabilidades específicas.

### Planejamento mensal

| Agente | Responsabilidade |
|---|---|
| Monthly Planning Analyst | Analisa os dados e identifica o cenário atual. |
| Strategic Ministry Consultant | Desenvolve recomendações e estratégias personalizadas. |
| Monthly Hours Distributor | Organiza a distribuição das horas disponíveis. |
| Monthly Ministry Planning Evaluator | Avalia a consistência do planejamento produzido. |

### Planejamento anual

| Agente | Responsabilidade |
|---|---|
| Annual Performance Analyst | Analisa o desempenho e os indicadores anuais. |
| Annual Planning Strategist | Desenvolve abordagens estratégicas para o período. |
| Annual Schedule Agent | Produz orientações para a organização mensal. |
| Annual Planning Evaluator | Avalia os resultados e a viabilidade do planejamento. |

### Fluxo de execução

O coordenador é responsável por organizar a comunicação entre os agentes e consolidar os resultados.

```mermaid
flowchart TD
    A[Dados do planejamento] --> B[Analyst Agent]
    B --> C[Strategist Agent]
    C --> D[Schedule Agent]
    D --> E[Evaluator Agent]
    E --> F[Presenter]
    F --> G[Resultado apresentado na interface]
```

O fluxo representa a organização conceitual dos planejamentos mensal e anual.

---

## 🧠 Decisões de arquitetura

Uma decisão importante no desenvolvimento foi separar os cálculos matemáticos realizados pela aplicação das interpretações produzidas pela inteligência artificial.

### Responsabilidades do Django

- Consultar e consolidar registros.
- Calcular horas realizadas.
- Determinar horas restantes.
- Distribuir matematicamente as metas.
- Validar informações.
- Controlar regras de negócio.

### Responsabilidades da inteligência artificial

- Interpretar dados consolidados.
- Identificar oportunidades.
- Elaborar recomendações.
- Desenvolver estratégias.
- Produzir orientações de planejamento.
- Avaliar resultados.

Essa divisão proporciona maior controle sobre os dados e reduz a dependência da IA para operações matemáticas que precisam ser determinísticas.

### Histórico de estratégias

O planejamento anual utiliza um modelo específico para armazenar o histórico das estratégias geradas.

Cada registro contempla:

- Identificador único da geração.
- Ano de serviço.
- Abordagem estratégica.
- Dados da estratégia em formato JSON.
- Data de criação.

Essa estrutura permite manter um histórico das abordagens produzidas pelo sistema.

---

## 🏗️ Arquitetura do sistema

A aplicação utiliza uma organização modular dentro do projeto Django, separando modelos, views, serviços, agentes especializados, templates e arquivos estáticos.

### Estrutura principal

```text
testimony_assistant/
│
├── testimony/
│   │
│   ├── models/
│   │   ├── letter.py
│   │   ├── territory.py
│   │   ├── person.py
│   │   ├── conversation.py
│   │   ├── delivery.py
│   │   ├── publication.py
│   │   ├── book.py
│   │   ├── magazine.py
│   │   ├── leaflet.py
│   │   ├── video.py
│   │   ├── study.py
│   │   ├── monthlyreport.py
│   │   └── annualplanninghistory.py
│   │
│   ├── views/
│   │   ├── homepage/
│   │   ├── letter/
│   │   ├── territory/
│   │   ├── person/
│   │   ├── conversation/
│   │   ├── publication/
│   │   ├── monthlyreport/
│   │   ├── planner/
│   │   └── dashboards/
│   │
│   ├── services/
│   │   ├── gemini_service.py
│   │   ├── annual_history_service.py
│   │   │
│   │   ├── agents/
│   │   │   └── planner/
│   │   │       ├── monthly/
│   │   │       │   ├── coordinators/
│   │   │       │   ├── presenters/
│   │   │       │   ├── monthly_planning_analyst.py
│   │       │   │   ├── planning_strategist_agent.py
│   │       │   │   ├── monthly_schedule_agent.py
│   │       │   │   └── planning_evaluator_agent.py
│   │       │   │
│   │       │   └── annual/
│   │       │       ├── cordinators/
│   │       │       ├── presenters/
│   │       │       ├── annual_planning_analyst.py
│   │       │       ├── annual_planning_strategist.py
│   │       │       ├── annual_schedule_agent.py
│   │       │       └── annual_planning_evaluator.py
│   │       │
│   │       └── dashboards/
│   │           └── ministry_vision/
│   │               ├── ministry_vision_analytics.py
│   │               ├── ministry_vision_presenter.py
│   │               └── ministry_vision_service.py
│   │
│   ├── templates/
│   ├── static/
│   │   └── testimony/
│   │       ├── css/
│   │       └── js/
│   │
│   └── migrations/
│
├── testimony_assistant/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── manage.py
├── requirements.txt
└── .env
```

---

## 🛠️ Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python | Linguagem principal do backend. |
| Django | Framework web e gerenciamento da aplicação. |
| Google Gemini | Inteligência artificial generativa. |
| Google Gen AI SDK | Integração com os modelos Gemini. |
| SQLite | Banco de dados configurado na aplicação. |
| HTML5 | Estrutura das interfaces. |
| CSS3 | Estilização das páginas. |
| JavaScript | Recursos interativos do frontend. |
| Bootstrap | Componentes e responsividade. |
| JSON | Comunicação estruturada entre agentes e armazenamento de estratégias. |

---

## ⚙️ Instalação

### Pré-requisitos

- Python compatível com a versão do Django utilizada.
- Git.
- Chave de API do Google Gemini.

### 1. Clone o repositório

```bash
git clone https://github.com/douglasferreirag/testimony_assistant.git

cd testimony_assistant
```

### 2. Crie um ambiente virtual

```bash
python -m venv venv
```

### 3. Ative o ambiente virtual

Windows:

```bash
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install Django==6.1 google-genai python-dotenv djangorestframework python-decouple
```

### 5. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
GEMINI_API_KEY=sua_chave_api
```

**Importante:** a configuração de produção deve utilizar uma `SECRET_KEY` segura, `DEBUG=False` e hosts explicitamente autorizados.

### 6. Execute as migrações

```bash
python manage.py migrate
```

### 7. Inicie o servidor

```bash
python manage.py runserver
```

A aplicação estará disponível em:

```text
http://127.0.0.1:8000/
```

---

## 📈 Roadmap

Possíveis evoluções do projeto:

- [ ] Aprimoramento dos dashboards analíticos.
- [ ] Implementação de testes automatizados.
- [ ] Melhorias no tratamento de falhas dos agentes.
- [ ] Ampliação dos recursos de visualização de dados.
- [ ] Exportação de relatórios.
- [ ] Aprimoramento da experiência do usuário.
- [ ] Evolução da infraestrutura para implantação em produção.

---

## 👨‍💻 Desenvolvedor

**Douglas Ferreira Gonçalves**

Estudante de Engenharia de Software, com interesse em desenvolvimento backend, Python, inteligência artificial e arquitetura de software.

O Testimony Assistant representa um projeto de aplicação prática de conhecimentos em desenvolvimento web, integração de APIs, modelagem de dados, organização de serviços e inteligência artificial generativa.

<br>

[![GitHub](https://img.shields.io/badge/GitHub-douglasferreirag-181717?style=for-the-badge&logo=github)](https://github.com/douglasferreirag)

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Perfil_Profissional-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/douglas-gon%C3%A7alves-1a1330166/)

---

<div align="center">

**Testimony Assistant — Desenvolvido com Python, Django e Inteligência Artificial.**

</div>
