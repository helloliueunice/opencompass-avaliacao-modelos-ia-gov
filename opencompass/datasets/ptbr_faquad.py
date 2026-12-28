"""Carregadores FaQuAD e FaQuAD-NLI para o dominio publico brasileiro."""

import json
from typing import List
from urllib.request import urlopen

from datasets import Dataset, DatasetDict, load_dataset

from opencompass.openicl.icl_evaluator import BaseEvaluator
from opencompass.registry import LOAD_DATASET
from opencompass.utils.text_postprocessors import general_postprocess

from .base import BaseDataset
from .ptbr_common import flatten_squad_answers

FAQUAD_GITHUB = {
    'train':
    'https://raw.githubusercontent.com/liafacom/faquad/master/data/train.json',
    'validation':
    'https://raw.githubusercontent.com/liafacom/faquad/master/data/dev.json',
    'dev':
    'https://raw.githubusercontent.com/liafacom/faquad/master/data/dev.json',
}


def _rows_from_squad(payload: dict) -> List[dict]:
    rows = []
    for article in payload.get('data', []):
        title = article.get('title', '')
        for paragraph in article.get('paragraphs', []):
            context = paragraph.get('context', '')
            for qa in paragraph.get('qas', []):
                answers = flatten_squad_answers(qa.get('answers'))
                if not answers:
                    continue
                rows.append({
                    'id': qa.get('id', ''),
                    'title': title,
                    'context': context,
                    'question': qa.get('question', ''),
                    'answers': answers,
                    'target': answers[0],
                })
    return rows


def _load_faquad_github(split: str) -> List[dict]:
    url = FAQUAD_GITHUB.get(split, FAQUAD_GITHUB['validation'])
    with urlopen(url, timeout=60) as response:  # nosec B310
        payload = json.loads(response.read().decode('utf-8'))
    return _rows_from_squad(payload)


def _rows_from_hf_faquad(raw) -> List[dict]:
    rows = []
    for item in raw:
        answers = flatten_squad_answers(item.get('answers'))
        if not answers:
            continue
        rows.append({
            'id': item.get('id', ''),
            'title': item.get('title', ''),
            'context': item.get('context', ''),
            'question': item.get('question', ''),
            'answers': answers,
            'target': answers[0],
        })
    return rows


@LOAD_DATASET.register_module()
class FaQuADDataset(BaseDataset):
    """FaQuAD original (eraldoluis/faquad), formato SQuAD."""

    @staticmethod
    def load(path: str = 'eraldoluis/faquad',
             name: str = 'plain_text',
             split: str = 'validation'):
        rows = []
        try:
            raw = load_dataset(path=path,
                               name=name,
                               split=split,
                               trust_remote_code=True)
            rows = _rows_from_hf_faquad(raw)
        except Exception:
            rows = _load_faquad_github(split)
        dataset = DatasetDict()
        dataset['test'] = Dataset.from_list(rows)
        dataset['train'] = dataset['test']
        return dataset


@LOAD_DATASET.register_module()
class FaQuADNLIDataset(BaseDataset):
    """FaQuAD-NLI (ruanchaves/faquad-nli)."""

    @staticmethod
    def load(path: str = 'ruanchaves/faquad-nli',
             name: str = None,
             split: str = 'test'):
        kwargs = {
            'path': path,
            'split': split,
            'trust_remote_code': True,
        }
        if name:
            kwargs['name'] = name
        raw = load_dataset(**kwargs)
        rows = []
        for item in raw:
            label = item.get('label')
            target = 'ADEQUADA' if int(label) == 1 else 'INADEQUADA'
            rows.append({
                'question': item.get('question', ''),
                'answer': item.get('answer', ''),
                'target': target,
                'title': item.get('document_title', ''),
            })
        dataset = DatasetDict()
        dataset['test'] = Dataset.from_list(rows)
        dataset['train'] = dataset['test']
        return dataset


class FaQuADEvaluator(BaseEvaluator):
    """Exact match simplificado para respostas extrativas em PT-BR."""

    def score(self, predictions, references):
        if len(predictions) != len(references):
            return {
                'error': 'predictions and references have different length'
            }
        correct = 0
        details = {}
        for idx, (pred, ref) in enumerate(zip(predictions, references)):
            pred_norm = general_postprocess(str(pred).split('\n')[0]).lower()
            if isinstance(ref, list):
                golds = [
                    general_postprocess(str(item)).lower() for item in ref
                ]
            else:
                golds = [general_postprocess(str(ref)).lower()]
            hit = any((gold and gold in pred_norm) or pred_norm == gold
                      for gold in golds)
            correct += int(hit)
            details[str(idx)] = {
                'pred': pred,
                'refr': ref,
                'is_correct': bool(hit),
            }
        total = len(predictions) or 1
        return {
            'accuracy': correct / total * 100,
            'score': correct / total * 100,
            'details': details,
        }
