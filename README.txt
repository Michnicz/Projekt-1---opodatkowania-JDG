# System Rozliczeń Podatkowych JDG

## 1. Opis projektu
 Program symuluje uproszczony system księgowy biura rachunkowego obsługującego jednoosobowe działalności 
 gospodarcze (JDG) w Polsce. Umożliwia rejestrację firm z wybraną formą opodatkowania 
 (ryczałt, podatek liniowy lub skala podatkowa), księgowanie uproszczonych faktur przychodowych i kosztowych 
 oraz generowanie czytelnego zestawienia należnego podatku dochodowego dla wszystkich obsługiwanych podmiotów.

## 2. Sposób uruchomienia
 Wymagana wersja Pythona:** Python 3.8 lub nowszy.
 Dodatkowe biblioteki:** `pytest` (do uruchomienia testów jednostkowych).
 
 from accounting import AccountingSystem

## 3. SPosób użycia
 A. Utworzenie instancji systemu księgowego
 system = AccountingSystem()
 
 B. Rejestracja firm z wybraną formą opodatkowania
 system.add_company("Top IT Services", "tax scale")
 system.add_company("Tailor et al.", "lump-sum", 0.15)
 system.add_company("Foo Bar Baz", "flat rate")
 
 C. Księgowanie faktur (przychodów i kosztów)
 system.add_invoice("Top IT Services", "revenue", 200000)
 system.add_invoice("Top IT Services", "cost", 30000)
 system.add_invoice("Tailor et al.", "revenue", 200000)
 system.add_invoice("Foo Bar Baz", "revenue", 200000)
 system.add_invoice("Foo Bar Baz", "cost", 30000)
 
 D. Wyświetlenie zestawienia wszystkich firm
 print(system)

## 4. Struktura rozwiązania (classes)
 Invoice – reprezentuje pojedynczą fakturę; przechowuje jej typ (revenue lub cost)
  oraz kwotę w formacie Decimal.
 Company – reprezentuje pojedynczą firmę; przechowuje przypisane do niej faktury, wybraną formę opodatkowania
  oraz zawiera logikę obliczania należnego podatku dochodowego.
 AccountingSystem – główna klasa przechowująca firmy w słowniku. Pozwala na rejestrację nowych firm, 
  księgowanie dla nich faktur oraz wygenerowanie zestawienia firm w tabeli wraz z ich fakturami i podatkami.
 Klasy wyjątków (CompanyAlreadyExistsError, CompanyNotFoundError, InvalidTaxationFormError) – dedykowane wyjątki informujące o błędach.

## 5. Przyjęte założenia
 Firmy identyfikowane są po unikalnej nazwie (klucz w słowniku).
 Do obliczeń użyto typu Decimal (zamiast float) dla pełnej dokładności, z zaokrągleniem wyniku do 2 miejsc po przecinku (ROUND_HALF_UP).
 Przy stracie (dochód <= 0) lub kwocie wolnej od podatku (na skali) podatek wynosi 0.00.

## 6. Uproszczenia względem rzeczywistych przepisów
 Brak podatku VAT (kwoty traktowane są jako netto).
 Jedna stała stawka ryczałtu przypisana do całej firmy (zamiast różnych stawek na poszczególnych fakturach).
 Brak ulg podatkowych oraz podziału na zaliczki miesięczne/kwartalne.