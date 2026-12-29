import unittest
import study


class StudyTests(unittest.TestCase):
    def test_report(self):
        import report
        rows = study.analyze()
        report.validate(rows)
        self.assertGreater(len(rows), 0)

    def test_missing_supply(self):
        self.assertFalse(study.eligible(dict(IsTrading="True",TotalCoinsMined="")))

    def test_lex_fixtures(self):
        import json
        from Starter_Files.lambda_function import lambda_handler
        for file in (study.ROOT/'Test_Cases').glob('*.txt'):
            event=json.loads(file.read_text())
            action=lambda_handler(event,None)['dialogAction']
            expected='Delegate' if file.stem=='correct_dialog' else 'ElicitSlot'
            self.assertEqual(action['type'],expected,file.name)
