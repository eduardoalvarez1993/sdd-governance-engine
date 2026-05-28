# Rule Authoring

Regras devem ser pequenas, testaveis e explicaveis.

## Contrato de uma regra

Cada regra deve declarar:

- codigo estavel;
- descricao;
- perfil minimo;
- severidade padrao;
- impacto padrao;
- se pode bloquear;
- evidencias necessarias;
- sugestao de reparo.

## Exemplo conceitual

```yaml
code: placeholder_detected
description: Detecta TODO, TBD, lorem ipsum e conteudo incompleto.
minimum_profile: lightweight
default_severity: HIGH
default_impact: HIGH
blocking: true
```

## Boas praticas

- Nao misturar regras de estrutura com semantica.
- Nao gerar relatorio dentro da regra.
- Nao calcular gate dentro do validator.
- Retornar findings padronizados.
- Cobrir cada regra com testes positivos e negativos.
- Manter mensagens acionaveis.
- Definir corretamente `minimum_profile`; a policy usa esse campo para habilitar ou ignorar findings.
- Nao colocar uma regra em `blocking_rules` de um perfil onde ela nao esteja habilitada.
