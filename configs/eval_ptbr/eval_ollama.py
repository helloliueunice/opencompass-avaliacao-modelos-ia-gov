"""Avaliacao PT-BR com modelo local via Ollama."""

from mmengine.config import read_base

with read_base():
    from opencompass.configs.eval_ptbr.datasets_ptbr import ptbr_datasets
    from opencompass.configs.eval_ptbr.models_ollama import models
    from opencompass.configs.eval_ptbr.summarizer_ptbr import summarizer

datasets = ptbr_datasets
models = models
summarizer = summarizer
