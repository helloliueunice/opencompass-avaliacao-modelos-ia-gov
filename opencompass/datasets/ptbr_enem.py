"""Carregadores de questoes do ENEM em portugues do Brasil."""

from typing import Optional

from datasets import Dataset, DatasetDict, load_dataset

from opencompass.registry import LOAD_DATASET

from .base import BaseDataset
from .ptbr_common import attach_letters, join_enem_question, normalize_label


def _as_dataset_dict(rows, split: str = 'test') -> DatasetDict:
    dataset = DatasetDict()
    dataset[split] = Dataset.from_list(rows)
    if split != 'train':
        dataset['train'] = dataset[split]
    return dataset


@LOAD_DATASET.register_module()
class ENEMMaritacaDataset(BaseDataset):
    """ENEM 2022-2024 publicado por maritaca-ai/enem.

    Campos reais: id, exam, question, description, alternatives, label.
    """

    @staticmethod
    def load(path: str = 'maritaca-ai/enem',
             name: str = '2024',
             split: str = 'train'):
        raw = load_dataset(path=path, name=name, split=split)
        rows = []
        for item in raw:
            alternatives = item.get('alternatives') or []
            letters = attach_letters(alternatives)
            label = normalize_label(item.get('label'), alternatives)
            if label not in letters:
                continue
            rows.append({
                'input':
                join_enem_question(item.get('question', ''),
                                   item.get('description')),
                'A':
                letters.get('A', ''),
                'B':
                letters.get('B', ''),
                'C':
                letters.get('C', ''),
                'D':
                letters.get('D', ''),
                'E':
                letters.get('E', ''),
                'target':
                label,
                'year':
                str(item.get('exam', name)),
            })
        return _as_dataset_dict(rows)


@LOAD_DATASET.register_module()
class ENEMChallengeDataset(BaseDataset):
    """ENEM Challenge (nicholasKluge/enem_challenge), split unico train."""

    @staticmethod
    def load(path: str = 'nicholasKluge/enem_challenge',
             name: Optional[str] = None,
             split: str = 'train'):
        kwargs = {'path': path, 'split': split}
        if name:
            kwargs['name'] = name
        raw = load_dataset(**kwargs)
        rows = []
        for item in raw:
            if item.get('nullified'):
                continue
            choices = item.get('choices') or {}
            texts = choices.get('text') or []
            labels = choices.get('label') or []
            letters = {}
            for idx, text in enumerate(texts):
                letter = labels[idx] if idx < len(labels) else None
                letter = normalize_label(letter or idx)
                letters[letter] = '' if text is None else str(text)
            target = normalize_label(item.get('answerKey'), texts)
            if not target or target not in letters:
                continue
            rows.append({
                'input': item.get('question', ''),
                'A': letters.get('A', ''),
                'B': letters.get('B', ''),
                'C': letters.get('C', ''),
                'D': letters.get('D', ''),
                'E': letters.get('E', ''),
                'target': target,
                'year': str(item.get('exam_year', '')),
            })
        return _as_dataset_dict(rows)
