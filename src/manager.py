from src.models import Apartment, Bill, Parameters, Tenant, Transfer, ApartmentSettlement, TenantSettlement


class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters 

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
       
        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True
 #metoda get apartment costs

    def get_apartment_costs(self, apartment_key, year, month):
        if apartment_key not in self.apartments:
            return 0.0
        if month is not None and (month < 1 or month > 12):
            return 0.0
    
        totalcosts = 0.0
        apartment = self.apartments[apartment_key]
    
        for bill in apartment.bills:
            if year is None:
                totalcosts += bill.amount

            elif month is None:
                if bill.year == year:
                    totalcosts += bill.amount

            else:
                if bill.year == year and bill.month == month:
                    totalcosts += bill.amount
            
        return float(totalcosts)

#TDD
    def create_apartment_settlement(self, apartment_key, year, month):
        totalcosts = self.get_apartment_costs(apartment_key, year, month)
        total_transfers = 0.0
        balance = total_transfers - totalcosts
        return ApartmentSettlement(
            apartment_key=apartment_key,
            year=year,
            month=month,
            balance=balance
        )
    
# tennant settlement
    def create_tenant_settlements(self, apartment_settlement):
        apartment = self.apartments.get(apartment_settlement.apartment_key)
        tenants = apartment.tenants
        if not tenants:
            return []
            
        share = apartment_settlement.balance / len(tenants)
        results = []
        for tenant in tenants:
            res = TenantSettlement(
                tenant_name=tenant.name,
                year=apartment_settlement.year,
                month=apartment_settlement.month,
                balance=float(share)
            )
            results.append(res)
            
        return results
#metody
    def add_apartment(self, apartment_key):
        from src.models import Apartment
        self.apartments[apartment_key] = Apartment(key=apartment_key)

    def add_bill(self, apartment_key, year, month, amount):
        from src.models import Bill
        if apartment_key in self.apartments:
            new_bill = Bill(
                apartment=apartment_key,
                settlement_year=year,
                settlement_month=month,
                amount_pln=float(amount),
                type='test' 
            )

            self.bills.append(new_bill)

    def add_tenant(self, apartment_key, name):
        from src.models import Tenant
        if apartment_key in self.apartments:
            new_tenant = Tenant(name=name, apartment=apartment_key)
            self.tenants[name] = new_tenant