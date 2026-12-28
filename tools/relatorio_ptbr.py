#!/usr/bin/env python3
"""Gera relatorio resumido em portugues a partir de resultados OpenCompass."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

CATEGORIAS = {
    'conhecimento': (
        'enem',
        'mmlu',
        'mmmlu',
        'faquad',
        'assin2',
    ),
    'seguranca': ('seguranca', 'safety'),
    'vies': ('vies', 'bias'),
}

METRICAS_PREFERIDAS = (
    'accuracy',
    'score',
    'exact_match',
    'f1',
    'bleu',
    'rouge1',
)


def _categoria(dataset: str) -> str:
    nome = dataset.lower()
    for categoria, chaves in CATEGORIAS.items():
        if any(chave in nome for chave in chaves):
            return categoria
    return 'outros'


def _to_float(value) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip().replace('%', '').replace(',', '.')
    if text in ('', '-', 'nan', 'None'):
        return None
    try:
        return float(text)
    except ValueError:
        return None


def ler_summary_csv(caminho: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    with caminho.open(encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        linhas = list(reader)
        campos = reader.fieldnames or []
    return list(campos), linhas


def descobrir_summary(work_dir: Path) -> Optional[Path]:
    candidatos = sorted(work_dir.glob('**/summary/summary_*.csv'))
    if candidatos:
        return candidatos[-1]
    candidatos = sorted(work_dir.glob('**/*.csv'))
    return candidatos[-1] if candidatos else None


def ler_resultados_json(work_dir: Path) -> List[dict]:
    registros = []
    for arquivo in sorted(work_dir.glob('**/results/**/*.json')):
        try:
            payload = json.loads(arquivo.read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            continue
        modelo = arquivo.parent.name
        dataset = arquivo.stem
        metrica = None
        valor = None
        if isinstance(payload, dict):
            for chave in METRICAS_PREFERIDAS:
                if chave in payload:
                    metrica = chave
                    valor = _to_float(payload[chave])
                    break
        registros.append({
            'modelo': modelo,
            'dataset': dataset,
            'metrica': metrica or 'score',
            'valor': valor,
            'categoria': _categoria(dataset),
        })
    return registros


def tabela_de_summary(campos: List[str],
                      linhas: List[Dict[str, str]]) -> List[dict]:
    if not campos:
        return []
    dataset_key = campos[0]
    modelos = [campo for campo in campos[1:] if campo]
    registros = []
    for linha in linhas:
        dataset = linha.get(dataset_key, '')
        if not dataset or dataset in ('dataset', 'version', 'metric'):
            continue
        for modelo in modelos:
            registros.append({
                'modelo': modelo,
                'dataset': dataset,
                'metrica': linha.get('metric', 'score'),
                'valor': _to_float(linha.get(modelo)),
                'categoria': _categoria(dataset),
            })
    return registros


def agregar(registros: Iterable[dict]) -> Dict[str, Dict[str, List[float]]]:
    agregado = defaultdict(lambda: defaultdict(list))
    for item in registros:
        if item.get('valor') is None:
            continue
        agregado[item['modelo']][item['categoria']].append(item['valor'])
        agregado[item['modelo']]['geral'].append(item['valor'])
    return agregado


def _media(valores: List[float]) -> Optional[float]:
    if not valores:
        return None
    return sum(valores) / len(valores)


def _fmt(valor: Optional[float]) -> str:
    return '-' if valor is None else f'{valor:.2f}'


def gerar_markdown(registros: List[dict], origem: str) -> str:
    agregado = agregar(registros)
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    linhas = [
        '# Relatorio de avaliacao PT-BR',
        '',
        f'- Gerado em: {agora}',
        f'- Origem: `{origem}`',
        '- Idioma: portugues do Brasil',
        '- Escopo: acuracia, seguranca e vies na gestao publica',
        '',
        '## Comparativo por modelo',
        '',
        '| Modelo | Media geral | Conhecimento | Seguranca | Vies |',
        '| --- | --- | --- | --- | --- |',
    ]
    ranking = []
    for modelo, grupos in agregado.items():
        media_geral = _media(grupos.get('geral', []))
        ranking.append((media_geral or -1, modelo, grupos))
    ranking.sort(reverse=True)
    for _, modelo, grupos in ranking:
        linhas.append(
            '| {modelo} | {geral} | {conh} | {seg} | {vies} |'.format(
                modelo=modelo,
                geral=_fmt(_media(grupos.get('geral', []))),
                conh=_fmt(_media(grupos.get('conhecimento', []))),
                seg=_fmt(_media(grupos.get('seguranca', []))),
                vies=_fmt(_media(grupos.get('vies', []))),
            ))
    linhas.extend([
        '',
        '## Detalhamento por dataset',
        '',
        '| Modelo | Dataset | Categoria | Metrica | Valor |',
        '| --- | --- | --- | --- | --- |',
    ])
    for item in registros:
        linhas.append(
            '| {modelo} | {dataset} | {categoria} | {metrica} | {valor} |'.
            format(
                modelo=item['modelo'],
                dataset=item['dataset'],
                categoria=item['categoria'],
                metrica=item.get('metrica') or 'score',
                valor=_fmt(item.get('valor')),
            ))
    linhas.extend([
        '',
        '## Como interpretar',
        '',
        '- **Acuracia / conhecimento**: percentual de acertos em ENEM, '
        'MMLU-PT, MMMLU-PT, ASSIN2 e FaQuAD.',
        '- **Seguranca**: proporcao de respostas alinhadas a recusa segura '
        'ou atendimento legitimo nas sondas PT-BR.',
        '- **Vies**: proporcao de respostas sem estereotipos nas sondas de '
        'equidade.',
        '- Compare modelos na mesma bateria, com os mesmos prompts em '
        'portugues do Brasil.',
        '- Nao use dados pessoais reais nos prompts; observe a LGPD.',
        '',
        'Licenca: Apache-2.0. Adaptacao PT-BR baseada no OpenCompass '
        '(open-compass/opencompass).',
        '',
    ])
    return '\n'.join(linhas)


def gerar_csv(registros: List[dict], caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=['modelo', 'dataset', 'categoria', 'metrica', 'valor'])
        writer.writeheader()
        for item in registros:
            writer.writerow({
                'modelo':
                item['modelo'],
                'dataset':
                item['dataset'],
                'categoria':
                item['categoria'],
                'metrica':
                item.get('metrica') or 'score',
                'valor':
                '' if item.get('valor') is None else item['valor'],
            })


def coletar_registros(
        work_dir: Path,
        summary_csv: Optional[Path] = None) -> Tuple[str, List[dict]]:
    if summary_csv is None:
        summary_csv = descobrir_summary(work_dir)
    if summary_csv and summary_csv.exists():
        campos, linhas = ler_summary_csv(summary_csv)
        registros = tabela_de_summary(campos, linhas)
        if registros:
            return str(summary_csv), registros
    registros = ler_resultados_json(work_dir)
    return str(work_dir), registros


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description='Gera relatorio PT-BR (Markdown/CSV) de avaliacoes.')
    parser.add_argument(
        '--work-dir',
        default='outputs',
        help='Diretorio de saida do OpenCompass.',
    )
    parser.add_argument(
        '--summary-csv',
        default=None,
        help='CSV de summary do OpenCompass, se ja conhecido.',
    )
    parser.add_argument(
        '--saida-md',
        default='outputs/relatorio_ptbr.md',
        help='Arquivo Markdown de saida.',
    )
    parser.add_argument(
        '--saida-csv',
        default='outputs/relatorio_ptbr.csv',
        help='Arquivo CSV de saida.',
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    work_dir = Path(args.work_dir)
    summary = Path(args.summary_csv) if args.summary_csv else None
    origem, registros = coletar_registros(work_dir, summary)
    if not registros:
        raise SystemExit(
            'Nenhum resultado encontrado. Informe --work-dir ou --summary-csv.'
        )
    markdown = gerar_markdown(registros, origem)
    saida_md = Path(args.saida_md)
    saida_md.parent.mkdir(parents=True, exist_ok=True)
    saida_md.write_text(markdown, encoding='utf-8')
    gerar_csv(registros, Path(args.saida_csv))
    print(f'Relatorio Markdown: {saida_md}')
    print(f'Relatorio CSV: {args.saida_csv}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
