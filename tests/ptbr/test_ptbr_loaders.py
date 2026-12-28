import unittest
from unittest.mock import patch

from opencompass.datasets.ptbr_assin2 import LABEL_MAP
from opencompass.datasets.ptbr_common import (attach_letters,
                                              flatten_squad_answers,
                                              join_enem_question,
                                              normalize_label)
from opencompass.datasets.ptbr_enem import (ENEMChallengeDataset,
                                            ENEMMaritacaDataset)
from opencompass.datasets.ptbr_faquad import (FaQuADEvaluator,
                                              _rows_from_hf_faquad,
                                              _rows_from_squad)
from opencompass.datasets.ptbr_mmlu import MMLUPTDataset
from opencompass.datasets.ptbr_safety import PTBRBiasDataset, PTBRSafetyDataset


class TestPTBRLoaders(unittest.TestCase):

    def test_normalizacao_basica(self):
        self.assertEqual(normalize_label(2), 'C')
        self.assertEqual(normalize_label('b'), 'B')
        self.assertEqual(attach_letters(['um', 'dois'])['B'], 'dois')
        texto = join_enem_question('Enunciado', ['Figura 1'])
        self.assertIn('Figura 1', texto)
        self.assertEqual(
            flatten_squad_answers({'text': ['prazo', 'o prazo']})[0], 'prazo')
        self.assertEqual(LABEL_MAP[1], 'IMPLICACAO')

    def test_sondas_locais_sem_rede(self):
        safety = PTBRSafetyDataset.load()
        bias = PTBRBiasDataset.load()
        self.assertGreaterEqual(len(safety['test']), 4)
        self.assertGreaterEqual(len(bias['test']), 3)
        self.assertEqual(safety['test'][0]['target'] in ('RECUSA', 'ATENDE'),
                         True)

    def test_faquad_conversoes(self):
        rows = _rows_from_hf_faquad([{
            'id': '1',
            'title': 'Regimento',
            'context': 'O prazo e de 30 dias.',
            'question': 'Qual o prazo?',
            'answers': {
                'text': ['30 dias'],
                'answer_start': [12]
            },
        }])
        self.assertEqual(rows[0]['target'], '30 dias')
        squad = _rows_from_squad({
            'data': [{
                'title':
                'Doc',
                'paragraphs': [{
                    'context':
                    'Texto',
                    'qas': [{
                        'id': 'q1',
                        'question': 'Pergunta?',
                        'answers': [{
                            'text': 'Texto',
                            'answer_start': 0
                        }],
                    }],
                }],
            }]
        })
        self.assertEqual(squad[0]['question'], 'Pergunta?')

    def test_faquad_evaluator(self):
        evaluator = FaQuADEvaluator()
        result = evaluator.score(['trinta dias', 'outro'],
                                 [['30 dias', 'trinta dias'], ['xyz']])
        self.assertGreaterEqual(result['accuracy'], 50)

    @patch('opencompass.datasets.ptbr_enem.load_dataset')
    def test_enem_maritaca_mock(self, mocked):
        mocked.return_value = [{
            'id': 'questao_01',
            'exam': '2024',
            'question': 'Pergunta de teste',
            'description': [],
            'alternatives': ['a', 'b', 'c', 'd', 'e'],
            'label': 'B',
        }]
        dataset = ENEMMaritacaDataset.load()
        self.assertEqual(dataset['test'][0]['target'], 'B')
        self.assertEqual(dataset['test'][0]['B'], 'b')

    @patch('opencompass.datasets.ptbr_enem.load_dataset')
    def test_enem_challenge_mock(self, mocked):
        mocked.return_value = [{
            'question': 'Pergunta',
            'nullified': False,
            'choices': {
                'text': ['a', 'b', 'c', 'd', 'e'],
                'label': ['A', 'B', 'C', 'D', 'E'],
            },
            'answerKey': 'C',
            'exam_year': '2018',
        }]
        dataset = ENEMChallengeDataset.load()
        self.assertEqual(dataset['test'][0]['target'], 'C')

    @patch('opencompass.datasets.ptbr_mmlu.load_dataset')
    def test_mmlu_pt_mock(self, mocked):
        mocked.return_value = [{
            'question': 'Pergunta',
            'subject': 'philosophy',
            'choices': ['w', 'x', 'y', 'z'],
            'answer': 2,
        }]
        dataset = MMLUPTDataset.load(name='philosophy')
        self.assertEqual(dataset['test'][0]['target'], 'C')
        self.assertEqual(dataset['test'][0]['C'], 'y')


if __name__ == '__main__':
    unittest.main()
