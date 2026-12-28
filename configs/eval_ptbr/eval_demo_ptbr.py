"""Bateria PT-BR reduzida para fumaca, com recorte de amostras."""

from mmengine.config import read_base

with read_base():
    from opencompass.configs.eval_ptbr.datasets_ptbr import ptbr_datasets
    from opencompass.configs.eval_ptbr.models_ollama import models
    from opencompass.configs.eval_ptbr.summarizer_ptbr import summarizer

datasets = []
for dataset in ptbr_datasets:
    item = dict(dataset)
    reader_cfg = dict(item.get('reader_cfg', {}))
    reader_cfg['test_range'] = '[0:4]'
    item['reader_cfg'] = reader_cfg
    item['abbr'] = 'demo_' + item['abbr']
    datasets.append(item)

models = models
summarizer = summarizer
