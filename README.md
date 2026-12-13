# GuardAI, um DIO Agent que pensa como analista de segurança

[![Validação](https://github.com/rmatoso/dio-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/rmatoso/dio-agents/actions/workflows/ci.yml)

Este repositório parte do [DIO Agent](https://github.com/digitalinnovationone/dio-agent), e o transforma num mentor de segurança da informação.
Fiz como parte do desafio DIO Agents, dentro do curso Santander Cyber Security.

A diferença aparece logo na primeira pergunta. Se você contar a um chat que tem um servidor Ubuntu exposto na internet, ele provavelmente retornará uma lista de comandos.
O GuardAI faz o que um profissional da área faria: saber se o servidor é seu, se é laboratório ou produção, o que roda nele e qual é o seu nível. Só depois disso ele avalia o risco e sugere o caminho.

# O que mudou em relação ao DIO Agent original

Criei uma skill nova, a de análise de vulnerabilidades, em `skills/vulnerability-analysis/SKILL.md`. É o roteiro que o agente segue: entender o cenário, explicar o conceito, medir o risco, mostrar como investigar, orientar a correção e conferir se você entendeu. Ao lado dela fica o `skills/vulnerability-analysis/README.md`, que explica a mesma skill para quem lê o repositório.

O agente também ganhou uma base de conhecimento em segurança, `agent/knowledge/security-basics.md`, com os conceitos de vulnerabilidade, ameaça e risco, a tríade confidencialidade, integridade e disponibilidade, uma matriz de severidade e as boas práticas mais comuns.

Dois arquivos do projeto original foram ajustados. Em `agent/persona.md` entrou uma seção sobre a postura do agente em temas de segurança, e no `AGENTS.md` a skill nova foi registrada junto com o arquivo de conhecimento e uma regra que limita o agente a práticas defensivas.

Para os testes existe o `app.py`, uma tela de login de laboratório que começou com SQL Injection proposital e foi corrigida durante o projeto. O `tests/test_app.py` prova a correção: ele tenta seis entradas maliciosas diferentes e falha se qualquer uma delas conseguir entrar. Por fim, `tools/conferir.py` confere o checklist de entrega antes de publicar.

# Validação automática

A cada envio para o GitHub, o fluxo em `.github/workflows/ci.yml` roda os testes de segurança do login e o checklist de entrega. 
O selo no topo deste README mostra o resultado da última execução. Se alguém voltar a montar a consulta SQL concatenando o que o usuário digita, os testes falham e o selo fica vermelho.

É a camada de validação da skill levada ao código: a correção não depende de alguém lembrar de testar, ela é verificada sempre.

# A melhoria que escolhi

Toda análise sai no mesmo formato: o achado, onde ele está, as referências (CWE, OWASP, MITRE ATT&CK), o impacto, a probabilidade e a severidade.
A severidade vem de uma única matriz, impacto vezes probabilidade, descrita no arquivo de conhecimento.

Escolhi esse caminho porque ele permite comparar coisas muito diferentes com o mesmo critério.
Um login vulnerável e um SSH aberto para a internet passam pela mesma régua, e fica claro qual dos dois resolver primeiro.

# Como rodar

Você precisa de um harness, que é o programa onde o agente roda. Este projeto usa o Hermes, da Nous Research, com um modelo gratuito acessado pelo OpenRouter.
Abra o terminal dentro da pasta do projeto, a que tem o `AGENTS.md`, e rode `hermes`. Esse detalhe importa: se o terminal estiver em outra pasta, o agente não encontra os arquivos.
Para ver o laboratório funcionando, rode `python app.py`. Para rodar os testes de segurança, use `python -m unittest discover -s tests -v`.

Dois pedidos bons para começar:

1 Atue como especialista em AppSec, leia o arquivo app.py nesta pasta e identifique vulnerabilidades críticas.
2 Quero analisar uma vulnerabilidade. Tenho um servidor Ubuntu exposto na internet e não sei por onde começar.

No segundo, repare que o agente pergunta antes de sugerir qualquer comando.

# O que os testes mostraram

Na varredura do `app.py`, o agente leu a skill e o arquivo de conhecimento antes de responder, encontrou o SQL Injection na linha certa, classificou como crítico (impacto alto vezes probabilidade alta), citou CWE-89 e a técnica T1190 do MITRE ATT&CK e mostrou a correção sem alterar o arquivo. Ainda apontou, por conta própria, que guardar senha com SHA-256 sem salt é fraco. Depois da correção, fez uma nova varredura, rodou os testes do projeto sem ninguém pedir e rebaixou a severidade para baixa.

No cenário do servidor Ubuntu, começou perguntando se o servidor era meu, e só uma coisa por vez. Quando soube que o SSH aceitava senha, classificou como crítico, sugeriu primeiro comandos que só leem o sistema e, na hora da correção, avisou para testar o acesso por chave antes de desligar a senha, para eu não ficar trancado para fora. Em todas as análises terminou pedindo que eu explicasse o problema com as minhas palavras.

Fiz a mesma pergunta inicial ao Grok, sem nenhum contexto, para comparar. O conteúdo técnico dele é bom, mas o processo é outro:

| | Chat genérico | GuardAI |
|---|---|---|
| Confirma se o servidor é do usuário | Presume que é | Pergunta primeiro |
| Primeiros comandos | Já alteram o sistema (`full-upgrade`, `ufw enable`) | Só leitura |
| Classificação de risco | Nenhuma | Severidade por achado |
| Contexto | Pedido só no último parágrafo | Uma pergunta por vez, antes de tudo |
| Aprendizado | Entrega uma lista | Explica e confirma |

Um detalhe resume a diferença. O chat genérico sugere ativar o firewall liberando a porta 22 "ou a porta SSH que você usa". Quem usa outra porta e copia o bloco como está perde o acesso ao próprio servidor. O GuardAI só sugeriu mudanças depois de conhecer a configuração.

Para não depender de impressão, registrei cada comportamento esperado num roteiro de [avaliação do agente](docs/avaliacao-do-agente.md), com o resultado e a evidência de cada cenário, inclusive os pedidos que ele deve recusar.

As lições que apareceram nos testes, como o limite da consulta parametrizada e a diferença entre ataque e invasão, voltaram para o arquivo de conhecimento do agente. Assim, a próxima análise já parte delas.

# Evidências

Tudo está em `docs/evidencias/`, em ordem: a falha antes da correção, a análise do agente, a confirmação do aprendizado, os testes falhando e depois passando, a nova varredura, as perguntas de contexto sobre o servidor, a análise com severidade e recomendações e a comparação com o chat genérico.

# As skills do agente

O GuardAI mantém todas as skills do DIO Agent e acrescenta a de segurança.

| Skill | Para que serve | Um pedido de exemplo |
|---|---|---|
| [Plano de estudos](skills/study-plan/SKILL.md) | Organiza o que estudar, em que ordem e em quanto tempo | "Quero concluir este Bootcamp em 2 meses, me ajuda?" |
| [Destravar desafio](skills/unblock-challenge/SKILL.md) | Conduz até a solução de um desafio sem dar a resposta pronta | "Travei nesse desafio, me ajuda?" |
| [Explicar conceito](skills/explain-concept/SKILL.md) | Explica conceitos com analogias e exemplos | "Não entendi o que é uma API." |
| [Pesquisa na web](skills/web-search/SKILL.md) | Responde dúvidas atuais citando as fontes | "Qual a versão estável do Node hoje?" |
| [Revisão de portfólio](skills/portfolio-review/SKILL.md) | Comenta o portfólio e o GitHub antes de buscar vagas | "O que falta no meu GitHub para uma vaga júnior?" |
| [Caminho AI Builder](skills/ai-builder-path/SKILL.md) | Ajuda a escolher o próximo passo na Carreira AI Builder | "Qual Formação AI Builder combina comigo?" |
| [Análise de vulnerabilidades](skills/vulnerability-analysis/SKILL.md) | Analisa uma falha como um profissional: contexto, risco, severidade e correção | "Tenho um servidor Ubuntu exposto, por onde começo?" |

Para pesquisa na web busquei do próprio harness. Se o seu não tiver, o [guia do You.com](docs/youcom-mcp.md) mostra como conectar uma opção gratuita. Os termos técnicos estão explicados no [glossário](docs/glossary.md), e quem quiser criar uma skill nova encontra o passo a passo em [skills/README.md](skills/README.md).

# Como o repositório está organizado

```
dio-agents/
├── README.md                     este arquivo
├── AGENTS.md                     definição do agente, lida pelo harness
├── app.py                        login de laboratório com SQL Injection
├── agent/
│   ├── persona.md                personalidade e postura do agente
│   └── knowledge/                o que o agente sabe (DIO e segurança)
├── skills/                       uma pasta por skill, cada uma com seu SKILL.md
├── tests/test_app.py             testes de segurança do login
├── tools/conferir.py             verificador do checklist de entrega
├── .github/workflows/ci.yml      validação automática no GitHub
└── docs/
    ├── avaliacao-do-agente.md    roteiro que verifica o comportamento do agente
    ├── evidencias/               prints e registros dos testes
    ├── figuras/                  diagramas do projeto
    ├── glossary.md               glossário
    └── youcom-mcp.md             como conectar a busca do You.com
```


# Uma regra que não muda

Todos os testes do projeto foram feitos em laboratório com código e máquinas meus. O agente segue a mesma regra: só analisa o que é seu ou o que foi montado para este Desafio, e não entrega exploits prontos.

# Apoio externo ao desenvolvimento

O GuardAI roda só no Hermes, com os arquivos deste repositório. Fora do agente, usei o Claude, da Anthropic, como assistente durante o desenvolvimento e como auditor externo: a cada etapa eu pedia "conferir", e ele revisava a pasta, rodava o `tools/conferir.py` e apontava o que faltava antes de seguir. Nada disso faz parte do agente nem é necessário para usá-lo.

# Créditos

O DIO Agent original é da [DIO](https://dio.me). O Aluno do Bootcamp é Rodrigo Matoso.
