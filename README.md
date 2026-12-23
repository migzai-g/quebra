# quebra

App de desktop para Linux: aprenda Python errando.

    python3 -m venv .venv && .venv/bin/pip install "pywebview[qt]"
    .venv/bin/python app.py
    sh instalar.sh   # atalho no menu

Aviso: o código digitado roda de verdade na sua máquina, sem sandbox.

## Criar exercícios
Adicione um `.json` em `exercicios/` (copie um existente) e reabra o app.
Campos: `id` (único), `titulo`, `explica`, `missao`, `inicial`, `dicas`, `resposta`
e a correção: `saida` (o que deve aparecer na tela) ou `teste` (asserts em Python).
