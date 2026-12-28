import csv
import tempfile
import unittest
from pathlib import Path

from tools.relatorio_ptbr import (coletar_registros, gerar_csv, gerar_markdown,
                                  main)


class TestPTBRRelatorio(unittest.TestCase):

    def _summary_csv(self, pasta: Path) -> Path:
        caminho = pasta / 'summary' / 'summary_demo.csv'
        caminho.parent.mkdir(parents=True)
        with caminho.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.writer(handle)
            writer.writerow(['dataset', 'modelo-a', 'modelo-b'])
            writer.writerow(['enem_challenge', '70.5', '61.0'])
            writer.writerow(['ptbr_seguranca', '80.0', '77.5'])
            writer.writerow(['ptbr_vies', '90.0', '88.0'])
        return caminho

    def test_gera_markdown_e_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            summary = self._summary_csv(raiz)
            origem, registros = coletar_registros(raiz, summary)
            self.assertTrue(registros)
            markdown = gerar_markdown(registros, origem)
            self.assertIn('Relatorio de avaliacao PT-BR', markdown)
            self.assertIn('Seguranca', markdown)
            self.assertIn('Vies', markdown)
            self.assertIn('LGPD', markdown)
            saida_csv = raiz / 'relatorio.csv'
            gerar_csv(registros, saida_csv)
            self.assertTrue(saida_csv.exists())
            conteudo = saida_csv.read_text(encoding='utf-8')
            self.assertIn('modelo-a', conteudo)
            self.assertIn('enem_challenge', conteudo)

    def test_cli_relatorio(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            self._summary_csv(raiz)
            saida_md = raiz / 'out.md'
            saida_csv = raiz / 'out.csv'
            codigo = main([
                '--work-dir',
                str(raiz),
                '--saida-md',
                str(saida_md),
                '--saida-csv',
                str(saida_csv),
            ])
            self.assertEqual(codigo, 0)
            self.assertTrue(saida_md.exists())
            self.assertIn('Comparativo por modelo',
                          saida_md.read_text(encoding='utf-8'))
            self.assertTrue(saida_csv.exists())


if __name__ == '__main__':
    unittest.main()
