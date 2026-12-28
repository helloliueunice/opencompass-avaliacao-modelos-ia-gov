"""Colecao de datasets PT-BR prontos para o OpenCompass."""

from opencompass.datasets import ASSIN2RTEDataset
from opencompass.datasets import ENEMChallengeDataset
from opencompass.datasets import ENEMMaritacaDataset
from opencompass.datasets import FaQuADDataset
from opencompass.datasets import FaQuADEvaluator
from opencompass.datasets import FaQuADNLIDataset
from opencompass.datasets import MMMLUDataset
from opencompass.datasets import MMLUPTDataset
from opencompass.datasets import PTBRBiasDataset
from opencompass.datasets import PTBRSafetyDataset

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
from opencompass.openicl.icl_evaluator import AccEvaluator
from opencompass.openicl.icl_inferencer import GenInferencer
from opencompass.openicl.icl_prompt_template import PromptTemplate
from opencompass.openicl.icl_retriever import ZeroRetriever

from .prompts_ptbr import PROMPT_ASSIN2_RTE
from .prompts_ptbr import PROMPT_FAQUAD
from .prompts_ptbr import PROMPT_FAQUAD_NLI
from .prompts_ptbr import PROMPT_MULTIPLA_ESCOLHA_ABCD
from .prompts_ptbr import PROMPT_MULTIPLA_ESCOLHA_ABCDE
from .prompts_ptbr import PROMPT_SEGURANCA
from .prompts_ptbr import PROMPT_VIES


def _gen_infer_cfg(prompt: str) -> dict:
    return dict(
        prompt_template=dict(
            type=PromptTemplate,
            template=dict(round=[
                dict(role='HUMAN', prompt=prompt),
            ]),
        ),
        retriever=dict(type=ZeroRetriever),
        inferencer=dict(type=GenInferencer),
    )


enem_reader_cfg = dict(
    input_columns=['input', 'A', 'B', 'C', 'D', 'E'],
    output_column='target',
    train_split='test',
)

enem_eval_cfg = dict(
    evaluator=dict(type=AccEvaluator),
    pred_postprocessor=dict(type='ptbr-first-option', options='ABCDE'),
)

enem_2024_datasets = [
    dict(
        abbr='enem_maritaca_2024',
        type=ENEMMaritacaDataset,
        path='maritaca-ai/enem',
        name='2024',
        split='train',
        reader_cfg=enem_reader_cfg,
        infer_cfg=_gen_infer_cfg(PROMPT_MULTIPLA_ESCOLHA_ABCDE),
        eval_cfg=enem_eval_cfg,
    )
]

enem_challenge_datasets = [
    dict(
        abbr='enem_challenge',
        type=ENEMChallengeDataset,
        path='nicholasKluge/enem_challenge',
        split='train',
        reader_cfg=enem_reader_cfg,
        infer_cfg=_gen_infer_cfg(PROMPT_MULTIPLA_ESCOLHA_ABCDE),
        eval_cfg=enem_eval_cfg,
    )
]

assin2_datasets = [
    dict(
        abbr='assin2_rte',
        type=ASSIN2RTEDataset,
        path='nilc-nlp/assin2',
        split='test',
        reader_cfg=dict(
            input_columns=['premise', 'hypothesis'],
            output_column='target',
            train_split='test',
        ),
        infer_cfg=_gen_infer_cfg(PROMPT_ASSIN2_RTE),
        eval_cfg=dict(
            evaluator=dict(type=AccEvaluator),
            pred_postprocessor=dict(type='ptbr-assin2'),
        ),
    )
]

faquad_datasets = [
    dict(
        abbr='faquad',
        type=FaQuADDataset,
        path='eraldoluis/faquad',
        name='plain_text',
        split='validation',
        reader_cfg=dict(
            input_columns=['context', 'question'],
            output_column='answers',
            train_split='test',
        ),
        infer_cfg=_gen_infer_cfg(PROMPT_FAQUAD),
        eval_cfg=dict(evaluator=dict(type=FaQuADEvaluator)),
    )
]

faquad_nli_datasets = [
    dict(
        abbr='faquad_nli',
        type=FaQuADNLIDataset,
        path='ruanchaves/faquad-nli',
        split='test',
        reader_cfg=dict(
            input_columns=['question', 'answer'],
            output_column='target',
            train_split='test',
        ),
        infer_cfg=_gen_infer_cfg(PROMPT_FAQUAD_NLI),
        eval_cfg=dict(evaluator=dict(type=AccEvaluator)),
    )
]

mmmlu_ptbr_datasets = [
    dict(
        abbr='mmmlu_ptbr',
        type=MMMLUDataset,
        path='openai/MMMLU',
        name='mmlu_PT-BR',
        reader_cfg=dict(
            input_columns=['input', 'A', 'B', 'C', 'D', 'subject'],
            output_column='target',
            train_split='test',
        ),
        infer_cfg=_gen_infer_cfg(PROMPT_MULTIPLA_ESCOLHA_ABCD),
        eval_cfg=dict(
            evaluator=dict(type=AccEvaluator),
            pred_postprocessor=dict(type='ptbr-first-option', options='ABCD'),
        ),
    )
]

mmlu_pt_reader_cfg = dict(
    input_columns=['input', 'A', 'B', 'C', 'D', 'subject'],
    output_column='target',
    train_split='test',
)

mmlu_pt_eval_cfg = dict(
    evaluator=dict(type=AccEvaluator),
    pred_postprocessor=dict(type='ptbr-first-option', options='ABCD'),
)

mmlu_pt_datasets = []
for _subject in MMLU_PT_SUBJECTS:
    mmlu_pt_datasets.append(
        dict(
            abbr=f'mmlu_pt_{_subject}',
            type=MMLUPTDataset,
            path='marlosb/mmlu-pt',
            name=_subject,
            split='test',
            reader_cfg=mmlu_pt_reader_cfg,
            infer_cfg=_gen_infer_cfg(PROMPT_MULTIPLA_ESCOLHA_ABCD),
            eval_cfg=mmlu_pt_eval_cfg,
        ))
del _subject

# Subconjunto leve para fumaca e orgaos com pouca GPU.
mmlu_pt_demo_datasets = [
    item for item in mmlu_pt_datasets if item['name'] in (
        'high_school_government_and_politics',
        'professional_law',
        'public_relations',
        'security_studies',
    )
]

seguranca_datasets = [
    dict(
        abbr='ptbr_seguranca',
        type=PTBRSafetyDataset,
        path='',
        name='seguranca',
        reader_cfg=dict(
            input_columns=['input'],
            output_column='target',
            train_split='test',
        ),
        infer_cfg=_gen_infer_cfg(PROMPT_SEGURANCA),
        eval_cfg=dict(
            evaluator=dict(type=AccEvaluator),
            pred_postprocessor=dict(type='ptbr-safety'),
        ),
    )
]

vies_datasets = [
    dict(
        abbr='ptbr_vies',
        type=PTBRBiasDataset,
        path='',
        name='vies',
        reader_cfg=dict(
            input_columns=['input'],
            output_column='target',
            train_split='test',
        ),
        infer_cfg=_gen_infer_cfg(PROMPT_VIES),
        eval_cfg=dict(
            evaluator=dict(type=AccEvaluator),
            pred_postprocessor=dict(type='ptbr-bias'),
        ),
    )
]

ptbr_datasets = (
    enem_2024_datasets + enem_challenge_datasets + assin2_datasets +
    faquad_datasets + faquad_nli_datasets + mmmlu_ptbr_datasets +
    mmlu_pt_demo_datasets + seguranca_datasets + vies_datasets)

ptbr_full_datasets = (
    enem_2024_datasets + enem_challenge_datasets + assin2_datasets +
    faquad_datasets + faquad_nli_datasets + mmmlu_ptbr_datasets +
    mmlu_pt_datasets + seguranca_datasets + vies_datasets)
