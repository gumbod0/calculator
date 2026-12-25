import os
from pathlib import Path
import subprocess
import sys
import unittest


CALCULATOR = Path(__file__).with_name("code")


class CalculatorTests(unittest.TestCase):
    def run_calculator(self, *answers):
        result = subprocess.run(
            [sys.executable, str(CALCULATOR)],
            input="".join(f"{answer}\n" for answer in answers),
            capture_output=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def test_decimal_comma_and_retry_of_second_operand(self):
        output = self.run_calculator("1", "2,5", "oops", "3.5", "6")

        self.assertEqual(output.count("Введите первое число:"), 1)
        self.assertEqual(output.count("Введите второе число:"), 2)
        self.assertIn("Результат: 2.5 + 3.5 = 6.0", output)

    def test_operator_symbols_match_menu_choices(self):
        for choice, symbol, expected in (
            ("1", "+", "10.0"),
            ("2", "-", "6.0"),
            ("3", "*", "16.0"),
            ("4", "/", "4.0"),
        ):
            with self.subTest(symbol=symbol):
                output = self.run_calculator(choice, "8", "2", symbol, "8", "2", "6")
                self.assertEqual(output.count(f"Результат: 8.0 {symbol} 2.0 = {expected}"), 2)

    def test_history_contains_only_successful_calculations(self):
        output = self.run_calculator(
            "3", "2", "3",
            "4", "1", "0",
            "1", "1e308", "1e308",
            "5", "6",
        )

        self.assertIn("деление на ноль", output)
        self.assertIn("результат выходит за пределы допустимого диапазона", output)
        history = output.split("--- История вычислений ---\n", 1)[1]
        records = history.split("\n\nВыберите операцию:", 1)[0].splitlines()
        self.assertEqual(records, ["2.0 * 3.0 = 6.0"])

    def test_non_finite_operand_is_requested_again(self):
        output = self.run_calculator("2", "inf", "8", "3", "6")

        self.assertIn("Введите конечное число", output)
        self.assertEqual(output.count("Введите первое число:"), 2)
        self.assertIn("Результат: 8.0 - 3.0 = 5.0", output)

    def test_end_of_input_exits_cleanly_during_an_operation(self):
        output = self.run_calculator("4", "8")

        self.assertIn("Введите второе число:", output)
        self.assertTrue(output.rstrip().endswith("До свидания!"))


if __name__ == "__main__":
    unittest.main()
