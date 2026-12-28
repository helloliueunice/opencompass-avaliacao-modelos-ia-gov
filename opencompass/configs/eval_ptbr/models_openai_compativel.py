"""API compativel com OpenAI, inclusive gateways internos do orgao."""

import os

from opencompass.models import OpenAI

api_meta_template = dict(round=[
    dict(role='HUMAN', api_role='HUMAN'),
    dict(role='BOT', api_role='BOT', generate=True),
])

_base = os.environ.get('OPENAI_BASE_URL', 'https://api.openai.com/v1/')
if not _base.endswith('/'):
    _base = _base + '/'
_chat_url = _base + 'chat/completions'

models = [
    dict(
        abbr='openai-compativel',
        type=OpenAI,
        path=os.environ.get('OPENAI_MODEL', 'gpt-4o-mini'),
        key='ENV',
        openai_api_base=_chat_url,
        meta_template=api_meta_template,
        query_per_second=1,
        max_out_len=1024,
        max_seq_len=4096,
        batch_size=4,
        temperature=0.0,
    ),
]
