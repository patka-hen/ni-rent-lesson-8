import pytest

from src.manager import Manager
from src.models import ApartmentEvent, ApartmentSettlement, Parameters


# Zgłoszenia/zdarzenia w mieszkaniu (data/apartment_events.json) - wcześniej w ogóle nietestowane

def test_apartment_events_are_loaded_from_json_file():
    manager = Manager(Parameters())
    assert manager.apartment_events == []  # nie są wczytywane domyślnie

    manager.load_additional_data()

    assert len(manager.apartment_events) == 3
    assert all(isinstance(event, ApartmentEvent) for event in manager.apartment_events)
    assert manager.apartment_events[1].tenant == 'tenant-1'
    assert manager.apartment_events[0].solved is False  # wartość domyślna


def test_report_contains_only_unsolved_events_by_default():
    manager = Manager(Parameters())
    manager.load_additional_data()
    manager.apartment_events[0].solved = True  # żarówka wymieniona

    report = manager.generate_apartment_events_report('apart-polanka')

    assert len(report) == 2
    assert all(not event.solved for event in report)


def test_report_can_contain_all_events():
    manager = Manager(Parameters())
    manager.load_additional_data()
    manager.apartment_events[0].solved = True

    report = manager.generate_apartment_events_report('apart-polanka', only_unsolved=False)

    assert len(report) == 3


def test_report_for_unknown_apartment_raises_error():
    manager = Manager(Parameters())
    manager.load_additional_data()

    with pytest.raises(ValueError):
        manager.generate_apartment_events_report('apart-nie-istnieje')


# Przypadki brzegowe rozliczeń, których raport pokrycia pokazywał na czerwono

def test_settlement_for_wrong_month_or_unknown_apartment():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_settlement('apart-polanka', 2025, 13)
    assert manager.get_settlement('apart-nie-istnieje', 2025, 1) is None


def test_tenants_settlements_for_wrong_data():
    manager = Manager(Parameters())

    wrong_month = ApartmentSettlement(key='x', apartment='apart-polanka', year=2025, month=1, total_due_pln=100.0)
    wrong_month.month = 0  # model nie waliduje miesiąca, więc ustawiamy go ręcznie
    with pytest.raises(ValueError):
        manager.create_tenants_settlements(wrong_month)

    unknown_apartment = ApartmentSettlement(key='y', apartment='apart-nie-istnieje', year=2025, month=1, total_due_pln=100.0)
    assert manager.create_tenants_settlements(unknown_apartment) is None


def test_wrong_month_and_apartment_in_debtors_and_bills_check():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_debtors('apart-polanka', 2025, 0)
    with pytest.raises(ValueError):
        manager.has_any_bills('apart-polanka', 2025, 13)
    with pytest.raises(ValueError):
        manager.has_any_bills('apart-nie-istnieje', 2025, 1)
