# Adaptacao PT-BR do OpenCompass

Este repositorio e uma **adaptacao em portugues do Brasil** do projeto
oficial [OpenCompass](https://github.com/open-compass/opencompass),
branch `main`, voltada a avaliacao de modelos de linguagem (LLMs) na
gestao publica brasileira (**BBSIA / LIIA-Enap**).

## Licenca e credito

- A licenca permanece **Apache License 2.0**. O arquivo [`LICENSE`](LICENSE)
  foi preservado integralmente, inclusive o aviso
  `Copyright 2020 OpenCompass Authors. All rights reserved.`
- Os creditos dos autores originais (`open-compass/opencompass`) devem ser
  mantidos em redistribuicoes.
- As modificacoes desta adaptacao (carregadores PT-BR, prompts, configs,
  relatorio, documentacao e CI) tambem sao distribuidas sob Apache-2.0.

## O que foi adaptado

- Pacote de avaliacao em `opencompass/configs/eval_ptbr/`
- Configuracoes prontas em `configs/eval_ptbr/`
- Carregadores para ENEM, ASSIN2, FaQuAD, MMLU-PT, MMMLU PT-BR e sondas
  locais de seguranca e vies
- Exemplos para Ollama, vLLM e APIs compativeis com OpenAI
- Relatorio resumido em `tools/relatorio_ptbr.py`
- Documentacao em [`README_pt-BR.md`](README_pt-BR.md)

Consulte o README em portugues para instalacao, execucao e cuidados de LGPD.
