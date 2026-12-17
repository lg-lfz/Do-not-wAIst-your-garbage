from config.klassen import MUELL_MAPPING, KLASSEN


def test_alle_klassen_vorhanden():
    assert len(KLASSEN) == 4


def test_jede_klasse_hat_behaelter():
    for klasse in KLASSEN:
        assert klasse in MUELL_MAPPING


def test_plastic_zuordnung():
    assert MUELL_MAPPING["PLASTIC"] == "Gelber Sack"


def test_paper_zuordnung():
    assert MUELL_MAPPING["PAPER"] == "Papiertonne"
