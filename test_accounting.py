from decimal import Decimal
import pytest
from accounting import (
    AccountingSystem,
    Company,
    Invoice,
    CompanyAlreadyExistsError,
    CompanyNotFoundError,
    InvalidTaxationFormError,
)


def test_create_invoice():
    inv = Invoice("revenue", 1500.50)
    assert inv.invoice_type() == "revenue"
    assert inv.amount() == Decimal("1500.50")


def test_create_invoice_invalid():
    with pytest.raises(ValueError):
        Invoice("unknown", 100)
    with pytest.raises(ValueError):
        Invoice("cost", -50)


def test_create_company_invalid():
    with pytest.raises(ValueError):
        Company("   ", "flat rate")
    with pytest.raises(InvalidTaxationFormError):
        Company("Firma X", "invalid form")
    with pytest.raises(ValueError):
        Company("Firma Y", "lump-sum")  # brak stawki ryczałtu
    with pytest.raises(ValueError):
        Company("Firma Z", "lump-sum", 0.08)  # nieobsługiwana stawka


def test_lump_sum_tax():
    system = AccountingSystem()
    system.add_company("Comapny 1", "lump-sum", 0.10)
    system.add_invoice("Comapny 1", "revenue", 200000)
    system.add_invoice("Comapny 1", "cost", 50000)  # koszt jest ignorowany
    assert system.companies()["Comapny 1"].calculate_tax() == Decimal("20000.00")

    system.add_company("Tailor et al.", "lump-sum", 0.15)
    system.add_invoice("Tailor et al.", "revenue", 200000)
    assert system.companies()["Tailor et al."].calculate_tax() == Decimal("30000.00")

    system.add_company("Fizz-buzz", "lump-sum", 0.17)
    system.add_invoice("Fizz-buzz", "revenue", 200000)
    assert system.companies()["Fizz-buzz"].calculate_tax() == Decimal("34000.00")


def test_flat_rate_tax():
    system = AccountingSystem()
    system.add_company("Foo Bar Baz", "flat rate")
    system.add_invoice("Foo Bar Baz", "revenue", 200000)
    system.add_invoice("Foo Bar Baz", "cost", 30000)
    # Dochód: 170 000 * 19% = 32 300.00
    assert system.companies()["Foo Bar Baz"].calculate_tax() == Decimal("32300.00")


def test_tax_scale_below_threshold():
    system = AccountingSystem()
    system.add_company("Mała Firma", "tax scale")
    system.add_invoice("Mała Firma", "revenue", 100000)
    system.add_invoice("Mała Firma", "cost", 20000)
    # Dochód: 80 000 * 12% - 3600 = 6000.00
    assert system.companies()["Mała Firma"].calculate_tax() == Decimal("6000.00")


def test_tax_scale_above_threshold():
    system = AccountingSystem()
    system.add_company("Top IT Services", "tax scale")
    system.add_invoice("Top IT Services", "revenue", 200000)
    system.add_invoice("Top IT Services", "cost", 30000)
    # Income: 170 000 -> 10800 + 32% * 50 000 = 26800.00
    assert system.companies()["Top IT Services"].calculate_tax() == Decimal("26800.00")


def test_negative_income_and_tax_free_amount():
    system = AccountingSystem()
    system.add_company("Strata Liniowy", "flat rate")
    system.add_invoice("Strata Liniowy", "revenue", 10000)
    system.add_invoice("Strata Liniowy", "cost", 15000)
    assert system.companies()["Strata Liniowy"].calculate_tax() == Decimal("0.00")

    system.add_company("Kwota Wolna Skala", "tax scale")
    system.add_invoice("Kwota Wolna Skala", "revenue", 20000)
    # Tax = -1200.00 < 0
    assert system.companies()["Kwota Wolna Skala"].calculate_tax() == Decimal("0.00")


def test_decimal_precision():
    system = AccountingSystem()
    system.add_company("Precyzja", "flat rate")
    system.add_invoice("Precyzja", "revenue", 100.10)
    system.add_invoice("Precyzja", "revenue", 200.20)
    # 300.30 * 0.19 = 57.057 -> zaokrąglenie do 57.06
    assert system.companies()["Precyzja"].calculate_tax() == Decimal("57.06")


def test_system_errors():
    system = AccountingSystem()
    system.add_company("Firma A", "flat rate")

    with pytest.raises(CompanyAlreadyExistsError):
        system.add_company("Firma A", "flat rate")

    with pytest.raises(CompanyNotFoundError):
        system.add_invoice("Nieistniejąca Firma", "revenue", 1000)


def test_repr_table():
    system = AccountingSystem()
    system.add_company("Comapny 1", "lump-sum", 0.10)
    system.add_invoice("Comapny 1", "revenue", 200000)

    table = repr(system)
    assert "| Company name | Taxation Form | Tax Due |" in table
    assert "| Comapny 1 | lump-sum (10%) | 20000.00 |" in table