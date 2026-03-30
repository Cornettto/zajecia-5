import unittest
from src.manager import Manager


class TestComplexIntegration(unittest.TestCase):
    def test_get_apartment_costs_logic(self):
        manager = Manager()
        manager.add_apartment('A1')
        manager.add_bill('A1', 2024, 3, 200.0)
        manager.add_bill('A1', 2024, 3, 250.0)
        manager.add_bill('A1', 2024, 4, 100.0)
    
        assert manager.get_apartment_costs('A1', 2024, 3) == 450.0 #poprawnie
        assert manager.get_apartment_costs('A1', 2024, 5) == 0.0 #jest ale bez rachunkow dla tg miesiaca
        assert manager.get_apartment_costs('B99', 2024, 3) == 0.0 #n ma

if __name__ == '__main__':
    unittest.main()