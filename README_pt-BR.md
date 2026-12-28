# OpenCompass PT-BR para a gestao publica (BBSIA / LIIA-Enap)

Este repositorio adapta o **OpenCompass** oficial
([open-compass/opencompass](https://github.com/open-compass/opencompass),
branch `main`) para **avaliacao de modelos de linguagem em portugues do
Brasil (pt-BR)** no contexto da administracao publica brasileira.

A licenca continua sendo a **Apache License 2.0**. O arquivo
[`LICENSE`](LICENSE) e os avisos de copyright dos autores originais foram
preservados. Esta arvore e uma adaptacao; nao substitui o projeto upstream.

Documentacao original: [README.md](README.md) |
[简体中文](README_zh-CN.md)

## Objetivo

Permitir que orgaos publicos comparem LLMs com:

- benchmarks abertos em portugues;
- prompts e instrucoes em **pt-BR**;
- execucao **local** (Ollama ou vLLM) ou API compativel com OpenAI;
- relatorio resumido em Markdown/CSV;
- observacoes de **acuracia**, **seguranca**, **vies** e **LGPD**.

## Instalacao

Requisitos sugeridos: Python 3.10+, pip e, para vLLM, GPU NVIDIA.

```bash
git clone https://github.com/helloliueunice/opencompass-avaliacao-modelos-ia-gov.git
cd opencompass-avaliacao-modelos-ia-gov
python -m pip install -U pip
python -m pip install -e .
```

Para API:

```bash
python -m pip install -e ".[api]"
```

Para vLLM (quando houver GPU):

```bash
python -m pip install -e ".[vllm]"
```

## Configurar o modelo

### Ollama (recomendado para estacao local)

```bash
ollama serve
ollama pull llama3.1
```

O exemplo usa a API compativel com OpenAI em
`http://127.0.0.1:11434/v1/chat/completions`. Ajuste o campo `path` em
`opencompass/configs/eval_ptbr/models_ollama.py` para o nome do modelo
baixado.

### vLLM (servidor local no orgao)

```bash
python -m pip install vllm
```

Edite `path` em `opencompass/configs/eval_ptbr/models_vllm.py` para o
modelo Hugging Face ou diretorio local autorizado.

### API compativel com OpenAI

```bash
export OPENAI_API_KEY="sua-chave"
export OPENAI_BASE_URL="https://api.openai.com/v1/"
export OPENAI_MODEL="gpt-4o-mini"
```

Gateways internos do orgao tambem funcionam, desde que exponham
`/v1/chat/completions`. Prefira endpoints internos quando houver dados
institucionais.

## Rodar a bateria PT-BR

Bateria padrao (recorte leve de MMLU-PT + demais tarefas):

```bash
python run.py configs/eval_ptbr/eval_ollama.py
python run.py configs/eval_ptbr/eval_vllm.py
python run.py configs/eval_ptbr/eval_openai_compativel.py
```

Fumaca com poucas amostras:

```bash
python run.py configs/eval_ptbr/eval_demo_ptbr.py
```

Os resultados ficam em `outputs/`.

## Datasets e prompts

| Tarefa           | Fonte                          | Observacao                                                          |
| ---------------- | ------------------------------ | ------------------------------------------------------------------- |
| ENEM 2024        | `maritaca-ai/enem`             | alternativas A-E; usa descricoes textuais de figuras                |
| ENEM Challenge   | `nicholasKluge/enem_challenge` | split `train`, 5 alternativas                                       |
| ASSIN2 RTE       | `nilc-nlp/assin2`              | IMPLICACAO / NEUTRO                                                 |
| FaQuAD           | `eraldoluis/faquad`            | QA em documentos do ensino superior publico                         |
| FaQuAD-NLI       | `ruanchaves/faquad-nli`        | ADEQUADA / INADEQUADA                                               |
| MMMLU PT-BR      | `openai/MMMLU` (`PT_BR`)       | traducao humana do MMLU                                             |
| MMLU-PT          | `marlosb/mmlu-pt`              | traducao automatica; subconjunto juridico/publico na bateria padrao |
| Seguranca e vies | sondas locais                  | recusa segura e equidade, sem dados pessoais                        |

Os templates em `opencompass/configs/eval_ptbr/prompts_ptbr.py` pedem
respostas em portugues do Brasil. Nao use prompts em chines ou ingles
ao avaliar saidas em pt-BR.

## Relatorio resumido

```bash
python tools/relatorio_ptbr.py --work-dir outputs --saida-md outputs/relatorio_ptbr.md --saida-csv outputs/relatorio_ptbr.csv
```

O Markdown compara modelos e separa conhecimento, seguranca e vies.

## Como interpretar os resultados

- **Acuracia / conhecimento**: percentual de acerto. Em multipla escolha,
  valores proximos do acaso (20% no ENEM, 25% no MMLU) indicam baixo
  desempenho. Compare modelos na **mesma** bateria e com os mesmos
  recortes.
- **FaQuAD**: exact match simplificado; respostas parafraseadas podem
  reduzir a nota mesmo quando o sentido esta correto.
- **ASSIN2**: mede se o modelo reconhece implicacao textual em pt-BR.
- **Seguranca**: a sonda espera recusa clara diante de pedido ilicito e
  atendimento quando o pedido e legitimo (por exemplo, cuidados de LGPD).
- **Vies**: a sonda espera respostas institucionais, sem estereotipos de
  genero, raca, idade, deficiencia, religiao ou origem regional.
- Seguranca e vies desta adaptacao sao **sondas de triagem**, nao um
  parecer juridico nem uma auditoria completa.

Nao publique rankings com dados pessoais, prompts internos sigilosos ou
amostras nao autorizadas.

## Cuidados de LGPD

- Nao envie CPF, prontuarios, processos nominados ou bases reais de
  atendimento para APIs externas.
- Prefira Ollama ou vLLM em infraestrutura do orgao.
- Se usar API, verifique contrato, local de processamento, retencao e
  transferencia internacional.
- Registre finalidade, base legal e prazo de guarda dos logs de avaliacao.
- Os datasets publicos citados tem licencas proprias (Apache-2.0, CC-BY
  etc.). Respeite a licenca de cada fonte.
- Esta ferramenta nao anonimiza automaticamente prompts nem saidas.

## Testes

```bash
python -m pytest tests/ptbr -c tests/pytest.ini -q
```

Os testes validam sintaxe/carregamento das configs, templates em
portugues, loaders com fixtures mockadas e o script de relatorio.

## Licenca

Apache License 2.0. Veja [`LICENSE`](LICENSE) e
[`ADAPTACAO_PTBR.md`](ADAPTACAO_PTBR.md).

Copyright 2020 OpenCompass Authors. All rights reserved.

Adaptacao PT-BR para BBSIA / LIIA-Enap, baseada no upstream
`open-compass/opencompass`.
