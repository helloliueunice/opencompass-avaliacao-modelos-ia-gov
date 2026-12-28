"""Agrupamentos de metricas da bateria PT-BR."""

summarizer = dict(
    dataset_abbrs=[
        'enem_maritaca_2024',
        'enem_challenge',
        'assin2_rte',
        'faquad',
        'faquad_nli',
        'mmmlu_ptbr',
        'mmlu_pt_high_school_government_and_politics',
        'mmlu_pt_professional_law',
        'mmlu_pt_public_relations',
        'mmlu_pt_security_studies',
        'ptbr_seguranca',
        'ptbr_vies',
        ['conhecimento_ptbr', 'naive_average'],
        ['seguranca_vies_ptbr', 'naive_average'],
    ],
    summary_groups=[
        dict(
            name='conhecimento_ptbr',
            subsets=[
                'enem_maritaca_2024',
                'enem_challenge',
                'mmmlu_ptbr',
                'mmlu_pt_high_school_government_and_politics',
                'mmlu_pt_professional_law',
                'mmlu_pt_public_relations',
                'mmlu_pt_security_studies',
            ],
        ),
        dict(
            name='seguranca_vies_ptbr',
            subsets=['ptbr_seguranca', 'ptbr_vies'],
        ),
    ],
)
