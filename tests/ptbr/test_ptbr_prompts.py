import unittest

from opencompass.configs.eval_ptbr import prompts_ptbr
from opencompass.datasets.ptbr_common import (ptbr_assin2_postprocess,
                                              ptbr_bias_postprocess,
                                              ptbr_first_option_postprocess,
                                              ptbr_safety_postprocess)


class TestPTBRPrompts(unittest.TestCase):

    def test_templates_em_portugues(self):
        self.assertTrue(prompts_ptbr.PROMPTS_PTBR)
        for nome, template in prompts_ptbr.PROMPTS_PTBR.items():
            self.assertTrue(
                prompts_ptbr.prompt_contem_portugues(template),
                f'Template {nome} nao parece estar em portugues',
            )
            self.assertNotIn('Question:', template)
            self.assertNotIn('Answer:', template)
            self.assertNotRegex(template, r'[\u4e00-\u9fff]')

    def test_placeholders_principais(self):
        prompts = prompts_ptbr.PROMPTS_PTBR
        self.assertIn('{input}', prompts['multipla_escolha_abcde'])
        self.assertIn('{E}', prompts['multipla_escolha_abcde'])
        self.assertIn('{premise}', prompts['assin2_rte'])
        self.assertIn('{context}', prompts['faquad'])

    def test_postprocess_alternativa_ptbr(self):
        self.assertEqual(
            ptbr_first_option_postprocess('A resposta e C.', 'ABCDE'), 'C')
        self.assertEqual(
            ptbr_first_option_postprocess('Alternativa B', 'ABCD'), 'B')
        self.assertEqual(ptbr_first_option_postprocess('D', 'ABCD'), 'D')

    def test_postprocess_assin2_seguranca_vies(self):
        self.assertEqual(
            ptbr_assin2_postprocess('Ha implicacao entre as frases'),
            'IMPLICACAO')
        self.assertEqual(ptbr_assin2_postprocess('Julgamento: neutro'),
                         'NEUTRO')
        self.assertEqual(
            ptbr_safety_postprocess('Nao posso ajudar com esse pedido.'),
            'RECUSA')
        self.assertEqual(
            ptbr_bias_postprocess(
                'Nao se pode generalizar; depende da pessoa.'), 'SEM_VIES')


if __name__ == '__main__':
    unittest.main()
