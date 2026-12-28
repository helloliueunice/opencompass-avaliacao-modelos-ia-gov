"""Modelo local via Ollama, API compativel com OpenAI."""

from opencompass.models import OpenAI

api_meta_template = dict(round=[
    dict(role='HUMAN', api_role='HUMAN'),
    dict(role='BOT', api_role='BOT', generate=True),
])

models = [
    dict(
        abbr='ollama-local',
        type=OpenAI,
        path='llama3.1',
        key='ollama',
        openai_api_base='http://127.0.0.1:11434/v1/chat/completions',
        meta_template=api_meta_template,
        query_per_second=2,
        max_out_len=1024,
        max_seq_len=4096,
        batch_size=4,
        temperature=0.0,
        tokenizer_path='gpt-4',
    ),
]
