#test 1
import unittest
from src.manager import Manager
from src.models import Parameters
from src.models import Bill
from src.models import TenantSettlement

class TestComplexIntegration(unittest.TestCase):
    def test_get_apartment_costs_logic(self):
        manager = Manager(Parameters())
        manager.add_apartment('apart-polanka')
        manager.add_bill('apart-polanka', 2024, 3, 200.0)
        manager.add_bill('apart-polanka', 2024, 3, 250.0)
        manager.add_bill('apart-polanka', 2024, 4, 100.0)
    
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024, 3), 450.0)
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024, 5), 0.0)
        self.assertEqual(manager.get_apartment_costs('apart-pol', 2024, 3), None)

    def test_flexible_costs_logic(self):
        manager = Manager(Parameters())
        manager.add_apartment('apart-polanka')
        manager.add_bill('apart-polanka', 2023, 12, 100.0)
        manager.add_bill('apart-polanka', 2024, 1, 200.0)
        manager.add_bill('apart-polanka', 2024, 2, 300.0)

        self.assertEqual(manager.get_apartment_costs('apart-polanka'), 600.0)
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024), 500.0)
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024, 13), 0.0)
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024, -1), 0.0)

    def test_apartment_costs_with_optional_parameters(self):
        manager = Manager(Parameters())
        manager.add_apartment('apart-polanka')
        manager.bills.append(Bill(apartment='apart-polanka', settlement_year=2025, settlement_month=2, amount_pln=1250.0, type='rent'))
        manager.bills.append(Bill(apartment='apart-polanka', settlement_year=2024, settlement_month=2, amount_pln=1150.0, type='rent'))
        manager.bills.append(Bill(apartment='apart-polanka', settlement_year=2024, settlement_month=1, amount_pln=222.0, type='electricity'))

        self.assertIsNone(manager.get_apartment_costs('apartment-1', 2024, 1))
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024, 3), 0.0)
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024, 1), 222.0)
        self.assertEqual(manager.get_apartment_costs('apart-polanka', 2024), 1372.0)
        self.assertEqual(manager.get_apartment_costs('apart-polanka'), 2622.0)

class TestApartmentSettlement(unittest.TestCase):
    def test_create_apartment_settlement_logic(self):
        manager = Manager(Parameters())
        manager.add_apartment('apart-polanka')
        manager.add_apartment('A2')
        manager.add_bill('apart-polanka', 2024, 3, 100.0)
        manager.add_bill('apart-polanka', 2024, 3, 50.0)
        
        settlement = manager.create_apartment_settlement('apart-polanka', 2024, 3)
        
        self.assertIsNotNone(settlement) 
        self.assertEqual(settlement.balance, -150.0) 
        self.assertEqual(settlement.year, 2024) 
        self.assertEqual(settlement.month, 3) 
        
        sett_empty = manager.create_apartment_settlement('apart-polanka', 2024, 4)
        self.assertEqual(sett_empty.balance, 0.0) 
        
        sett_new = manager.create_apartment_settlement('A2', 2024, 3)
        self.assertEqual(sett_new.balance, 0.0) 
        
        self.assertTrue(hasattr(settlement, 'balance')) 
        self.assertIsInstance(settlement, ApartmentSettlement)

    def test_create_tenant_settlements_logic(self):
        manager = Manager(Parameters())
        manager.add_apartment('apart-polanka')
        manager.add_bill('apart-polanka', 2024, 3, 300.0)
        apt_settlement = manager.create_apartment_settlement('apart-polanka', 2024, 3)

        manager.add_tenant('apart-polanka', 'Tomek')
        manager.add_tenant('apart-polanka', 'Ania')
    
        tenant_settlements = manager.create_tenant_settlements(apt_settlement)

        self.assertEqual(len(tenant_settlements), 2)
        self.assertEqual(tenant_settlements[0].balance, -150.0)
        self.assertEqual(tenant_settlements[1].balance, -150.0)
        self.assertIsInstance(tenant_settlements[0], TenantSettlement)

        manager_single = Manager(Parameters())
        manager_single.add_apartment('B2')
        manager_single.add_bill('B2', 2024, 3, 300.0)
        manager_single.add_tenant('B2', 'Solo')
        apt_settlement_2 = manager_single.create_apartment_settlement('B2', 2024, 3)
    
        res_single = manager_single.create_tenant_settlements(apt_settlement_2)
        self.assertEqual(len(res_single), 1)
        self.assertEqual(res_single[0].balance, -300.0)
        self.assertEqual(res_single[0].tenant_name, 'Solo')

        manager_empty = Manager(Parameters())
        manager_empty.add_apartment('C3')
        apt_settlement_3 = manager_empty.create_apartment_settlement('C3', 2024, 3)
    
        res_empty = manager_empty.create_tenant_settlements(apt_settlement_3)
        self.assertEqual(len(res_empty), 0)
        self.assertEqual(res_empty, [])

if __name__ == '__main__':
    unittest.main()