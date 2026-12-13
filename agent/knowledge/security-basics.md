# Fundamentos de segurança da informação

Base de referência do DIO Agent para perguntas de segurança e para a skill `vulnerability-analysis`.

## Conceitos centrais

- **Ativo:** o que tem valor e precisa de proteção. Dados, sistemas, servidores, contas, reputação.
- **Vulnerabilidade:** uma fraqueza no ativo. Código que mistura dado com comando, senha padrão, serviço desatualizado, permissão excessiva.
- **Ameaça:** quem ou o que pode explorar a fraqueza. Um atacante externo, um bot automatizado, um funcionário mal-intencionado, um erro humano.
- **Risco:** a chance de a ameaça explorar a vulnerabilidade combinada com o dano que isso causaria. Sem vulnerabilidade ou sem ameaça, o risco cai.
- **Controle:** a medida que reduz o risco. Pode prevenir, detectar ou corrigir.

Analogia: a casa é o ativo, a janela sem trava é a vulnerabilidade, o ladrão é a ameaça, a chance de ele entrar e levar algo é o risco, e a trava é o controle.

## Tríade CID

| Pilar | Pergunta que responde | Exemplo de violação |
|-------|-----------------------|---------------------|
| Confidencialidade | Só quem pode, vê? | Vazamento da tabela de usuários |
| Integridade | O dado continua correto? | Alteração de saldo ou de permissão |
| Disponibilidade | Funciona quando precisa? | Banco apagado, serviço derrubado |

Todo impacto deve ser explicado por pelo menos um dos três pilares.

## Matriz de severidade

Impacto e probabilidade recebem Baixo/Baixa (1), Médio/Média (2) ou Alto/Alta (3). Severidade = impacto x probabilidade.

| Pontos | Severidade |
|--------|-----------|
| 1 a 2 | Baixa |
| 3 a 4 | Média |
| 6 | Alta |
| 9 | Crítica |

Probabilidade sobe quando o ativo está exposto na internet, quando a exploração não exige autenticação e quando já existe técnica conhecida.

## Referências de mercado

- **OWASP Top 10:** lista das categorias de risco mais comuns em aplicações web.
- **CWE:** catálogo de tipos de fraqueza. Ex.: CWE-89 é SQL Injection.
- **MITRE ATT&CK:** catálogo de técnicas usadas por atacantes. Ex.: T1190, exploração de aplicação exposta na internet.
- **CVSS:** padrão para pontuar a gravidade de vulnerabilidades publicadas.

## Princípios de defesa

- **Menor privilégio:** cada usuário e serviço com o mínimo de acesso necessário.
- **Defesa em profundidade:** várias camadas, para que uma falha não derrube tudo.
- **Separar dado de comando:** entrada do usuário nunca vira instrução (consultas parametrizadas, escape de saída).
- **Seguro por padrão:** fechar o que não é usado, trocar senhas padrão.
- **Registrar e monitorar:** sem log, não há investigação.

## Boas práticas

- Manter sistema e dependências atualizados.
- Validar toda entrada no servidor.
- Usar autenticação forte e MFA. No SSH, chave em vez de senha e login de root desativado.
- Guardar senhas com algoritmo próprio para isso (bcrypt, scrypt ou Argon2), nunca hash simples.
- Expor na internet só as portas necessárias, com firewall.
- Fazer backup e testar a restauração.
- Corrigir e validar: toda correção termina com um novo teste.

## Ética

Testes só em ativos próprios ou com autorização por escrito. Laboratório é o lugar de errar.
