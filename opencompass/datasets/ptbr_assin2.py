"""Carregador do ASSIN2 (nilc-nlp/assin2) para inferencia textual."""

from datasets import Dataset, DatasetDict, load_dataset

from opencompass.registry import LOAD_DATASET

from .base import BaseDataset

LABEL_MAP = {
    0: 'NEUTRO',
    1: 'IMPLICACAO',
    '0': 'NEUTRO',
    '1': 'IMPLICACAO',
    'NONE': 'NEUTRO',
    'ENTAILMENT': 'IMPLICACAO',
    'None': 'NEUTRO',
    'Entailment': 'IMPLICACAO',
}


@LOAD_DATASET.register_module()
class ASSIN2RTEDataset(BaseDataset):
    """ASSIN 2: premise, hypothesis, entailment_judgment."""

    @staticmethod
    def load(path: str = 'nilc-nlp/assin2',
             name: str = None,
             split: str = 'test'):
        kwargs = {'path': path, 'split': split}
        if name:
            kwargs['name'] = name
        raw = load_dataset(**kwargs)
        rows = []
        for item in raw:
            judgment = item.get('entailment_judgment')
            target = LABEL_MAP.get(judgment, LABEL_MAP.get(str(judgment)))
            if target is None:
                continue
            rows.append({
                'premise': item.get('premise', ''),
                'hypothesis': item.get('hypothesis', ''),
                'target': target,
            })
        dataset = DatasetDict()
        dataset['test'] = Dataset.from_list(rows)
        dataset['train'] = dataset['test']
        return dataset
