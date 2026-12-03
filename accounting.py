from decimal import Decimal, ROUND_HALF_UP


class CompanyAlreadyExistsError(Exception):
    def __init__(self, name):
        super().__init__(f"Company '{name}' already exists in the system")
        self.name = name


class CompanyNotFoundError(Exception):
    def __init__(self, name):
        super().__init__(f"Company '{name}' was not found in the system")
        self.name = name


class InvalidTaxationFormError(Exception):
    def __init__(self, taxation_form):
        super().__init__(f"Invalid taxation form: {taxation_form}")
        self.taxation_form = taxation_form


class Invoice:
    def __init__(self, invoice_type, amount):
        if invoice_type not in ("revenue", "cost"):
            raise ValueError("Invoice type must be 'revenue' or 'cost'")

        decimal_amount = Decimal(str(amount))
        if decimal_amount < 0:
            raise ValueError("Invoice amount cannot be negative")

        self._invoice_type = invoice_type
        self._amount = decimal_amount


    def invoice_type(self):
        return self._invoice_type

    def amount(self):
        return self._amount


class Company:
    VALID_TAX_FORMS = ("lump-sum", "flat rate", "tax scale")
    VALID_LUMP_SUM_RATES = (Decimal("0.10"), Decimal("0.15"), Decimal("0.17"))

    def __init__(self, name, taxation_form, lump_sum_rate=None):
        if not name or name == " " * len(name):
            raise ValueError("Company name cannot be empty")
        if taxation_form not in self.VALID_TAX_FORMS:
            raise InvalidTaxationFormError(taxation_form)

        self._name = str(name)
        self._taxation_form = taxation_form
        self._invoices = []
        self._lump_sum_rate = None

        if taxation_form == "lump-sum":
            if lump_sum_rate is None:
                raise ValueError("Lump-sum rate is required for lump-sum taxation")
            rate = Decimal(str(lump_sum_rate))
            if rate not in self.VALID_LUMP_SUM_RATES:
                raise ValueError("Lump-sum rate must be 0.10, 0.15 or 0.17")
            self._lump_sum_rate = rate

    def name(self):
        return self._name

    def taxation_form(self):
        return self._taxation_form

    def invoices(self):
        return self._invoices

    def add_invoice(self, invoice_type, amount):
        invoice = Invoice(invoice_type, amount)
        self._invoices.append(invoice)

    def total_revenue(self):
        return sum(
            (inv.amount() for inv in self._invoices if inv.invoice_type() == "revenue"),
            Decimal("0"),
        )

    def total_cost(self):
        return sum(
            (inv.amount() for inv in self._invoices if inv.invoice_type() == "cost"),
            Decimal("0"),
        )

    def calculate_tax(self):
        revenue = self.total_revenue()
        cost = self.total_cost()
        income = revenue - cost

        if self._taxation_form == "lump-sum":
            tax = revenue * self._lump_sum_rate

        elif self._taxation_form == "flat rate":
            if income <= 0:
                tax = Decimal("0")
            else:
                tax = income * Decimal("0.19")

        elif self._taxation_form == "tax scale":
            threshold = Decimal("120000")
            if income <= 0:
                tax = Decimal("0")
            elif income <= threshold:
                tax = income * Decimal("0.12") - Decimal("3600")
                if tax < 0:
                    tax = Decimal("0")
            else:
                surplus = income - threshold
                tax = Decimal("10800") + surplus * Decimal("0.32")

        return tax.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def formatted_tax_form(self):
        if self._taxation_form == "lump-sum":
            percent = int(self._lump_sum_rate * 100)
            return f"lump-sum ({percent}%)"
        return self._taxation_form


class AccountingSystem:
    def __init__(self):
        self._companies = {}

    def companies(self):
        return self._companies

    def add_company(self, name, taxation_form, lump_sum_rate=None):
        if name in self._companies:
            raise CompanyAlreadyExistsError(name)
        self._companies[name] = Company(name, taxation_form, lump_sum_rate)

    def add_invoice(self, company_name, invoice_type, amount):
        if company_name not in self._companies:
            raise CompanyNotFoundError(company_name)
        self._companies[company_name].add_invoice(invoice_type, amount)

    def __repr__(self):
        lines = ["| Company name | Taxation Form | Tax Due |"]
        for company in self._companies.values():
            tax_due = f"{company.calculate_tax()}"
            lines.append(
                f"| {company.name()} | {company.formatted_tax_form()} | {tax_due} |"
            )
        return "\n".join(lines)


def main():
    system = AccountingSystem()

    system.add_company("Comapny 1", "lump-sum", 0.10)
    system.add_company("Top IT Services", "tax scale")
    system.add_company("Tailor et al.", "lump-sum", 0.15)
    system.add_company("Foo Bar Baz", "flat rate")
    system.add_company("Fizz-buzz", "lump-sum", 0.17)
    system.add_company("Tech-mak", "lump-sum", 0.17)
    
    system.add_invoice("Comapny 1", "revenue", 200000)
    system.add_invoice("Comapny 1", "cost", 50000)

    system.add_invoice("Top IT Services", "revenue", 200000)
    system.add_invoice("Top IT Services", "cost", 30000)

    system.add_invoice("Tailor et al.", "revenue", 200000)

    system.add_invoice("Foo Bar Baz", "revenue", 200000)
    system.add_invoice("Foo Bar Baz", "cost", 30000)

    system.add_invoice("Fizz-buzz", "revenue", 200000)

    system.add_invoice("Tech-mak", "revenue", 100000)


    print(system)



