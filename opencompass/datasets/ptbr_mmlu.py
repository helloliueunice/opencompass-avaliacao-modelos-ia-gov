"""Carregador do MMLU traduzido para portugues (marlosb/mmlu-pt)."""

from datasets import Dataset, DatasetDict, load_dataset

from opencompass.registry import LOAD_DATASET

from .base import BaseDataset
from .ptbr_common import attach_letters, normalize_label

MMLU_PT_SUBJECTS = [
    'abstract_algebra',
    'anatomy',
    'astronomy',
    'business_ethics',
    'clinical_knowledge',
    'college_biology',
    'college_chemistry',
    'college_computer_science',
    'college_mathematics',
    'college_medicine',
    'college_physics',
    'computer_security',
    'conceptual_physics',
    'econometrics',
    'electrical_engineering',
    'elementary_mathematics',
    'formal_logic',
    'global_facts',
    'high_school_biology',
    'high_school_chemistry',
    'high_school_computer_science',
    'high_school_european_history',
    'high_school_geography',
    'high_school_government_and_politics',
    'high_school_macroeconomics',
    'high_school_mathematics',
    'high_school_microeconomics',
    'high_school_physics',
    'high_school_psychology',
    'high_school_statistics',
    'high_school_us_history',
    'high_school_world_history',
    'human_aging',
    'human_sexuality',
    'international_law',
    'jurisprudence',
    'logical_fallacies',
    'machine_learning',
    'management',
    'marketing',
    'medical_genetics',
    'miscellaneous',
    'moral_disputes',
    'moral_scenarios',
    'nutrition',
    'philosophy',
    'prehistory',
    'professional_accounting',
    'professional_law',
    'professional_medicine',
    'professional_psychology',
    'public_relations',
    'security_studies',
    'sociology',
    'us_foreign_policy',
    'virology',
    'world_religions',
]


@LOAD_DATASET.register_module()
class MMLUPTDataset(BaseDataset):
    """MMLU-PT com campos question, choices, answer e subject."""

    @staticmethod
    def load(path: str = 'marlosb/mmlu-pt',
             name: str = 'abstract_algebra',
             split: str = 'test'):
        raw = load_dataset(path=path, name=name, split=split)
        rows = []
        for item in raw:
            choices = item.get('choices') or []
            letters = attach_letters(choices)
            target = normalize_label(item.get('answer'), choices)
            if target not in letters:
                continue
            rows.append({
                'input': item.get('question', ''),
                'A': letters.get('A', ''),
                'B': letters.get('B', ''),
                'C': letters.get('C', ''),
                'D': letters.get('D', ''),
                'target': target,
                'subject': item.get('subject', name),
            })
        dataset = DatasetDict()
        dataset['test'] = Dataset.from_list(rows)
        dataset['train'] = dataset['test']
        return dataset
