import ast
import os
import unittest

from mmengine.config import Config

ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_DIR = os.path.join(ROOT, 'opencompass', 'configs', 'eval_ptbr')
RUN_DIR = os.path.join(ROOT, 'configs', 'eval_ptbr')


class TestPTBRConfigs(unittest.TestCase):

    def test_config_files_existem(self):
        esperados = [
            os.path.join(CONFIG_DIR, 'prompts_ptbr.py'),
            os.path.join(CONFIG_DIR, 'datasets_ptbr.py'),
            os.path.join(CONFIG_DIR, 'models_ollama.py'),
            os.path.join(CONFIG_DIR, 'models_vllm.py'),
            os.path.join(CONFIG_DIR, 'models_openai_compativel.py'),
            os.path.join(CONFIG_DIR, 'summarizer_ptbr.py'),
            os.path.join(RUN_DIR, 'eval_ollama.py'),
            os.path.join(RUN_DIR, 'eval_vllm.py'),
            os.path.join(RUN_DIR, 'eval_openai_compativel.py'),
            os.path.join(RUN_DIR, 'eval_demo_ptbr.py'),
        ]
        for caminho in esperados:
            self.assertTrue(os.path.isfile(caminho), caminho)

    def test_sintaxe_das_configs(self):
        for pasta in (CONFIG_DIR, RUN_DIR):
            for nome in os.listdir(pasta):
                if not nome.endswith('.py'):
                    continue
                caminho = os.path.join(pasta, nome)
                with open(caminho, encoding='utf-8') as handle:
                    ast.parse(handle.read(), filename=caminho)

    def test_carrega_bateria_ptbr(self):
        from opencompass.configs.eval_ptbr.datasets_ptbr import ptbr_datasets
        self.assertGreaterEqual(len(ptbr_datasets), 8)
        abbrs = [item['abbr'] for item in ptbr_datasets]
        for esperado in (
                'enem_maritaca_2024',
                'enem_challenge',
                'assin2_rte',
                'faquad',
                'mmmlu_ptbr',
                'ptbr_seguranca',
                'ptbr_vies',
        ):
            self.assertIn(esperado, abbrs)
        for item in ptbr_datasets:
            self.assertIn('infer_cfg', item)
            self.assertIn('eval_cfg', item)
            self.assertIn('reader_cfg', item)

    def test_carrega_configs_de_execucao(self):
        for nome in ('eval_ollama.py', 'eval_openai_compativel.py',
                     'eval_demo_ptbr.py'):
            cfg = Config.fromfile(os.path.join(RUN_DIR, nome))
            self.assertTrue(cfg.datasets)
            self.assertTrue(cfg.models)

    def test_modelos_locais_e_api(self):
        from opencompass.configs.eval_ptbr.models_ollama import \
            models as ollama
        from opencompass.configs.eval_ptbr.models_openai_compativel import \
            models as api
        from opencompass.configs.eval_ptbr.models_vllm import models as vllm
        self.assertIn('11434', ollama[0]['openai_api_base'])
        self.assertEqual(vllm[0]['abbr'], 'vllm-local')
        self.assertEqual(api[0]['key'], 'ENV')
        self.assertTrue(api[0]['openai_api_base'].endswith('chat/completions'))


if __name__ == '__main__':
    unittest.main()
