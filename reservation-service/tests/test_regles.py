import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock

from app import verifier_dates, verifier_chevauchement


class TestReglesReservation(unittest.TestCase):

    # RG1 : empêcher les réservations qui se chevauchent
    def test_chevauchement_detecte(self):
        cursor = Mock()
        cursor.fetchone.return_value = (1,)

        debut = datetime.now() + timedelta(days=5)
        fin = debut + timedelta(hours=2)

        resultat = verifier_chevauchement(
            cursor, 1, debut, fin
        )

        self.assertTrue(resultat)

    def test_absence_chevauchement(self):
        cursor = Mock()
        cursor.fetchone.return_value = None

        debut = datetime.now() + timedelta(days=5)
        fin = debut + timedelta(hours=2)

        resultat = verifier_chevauchement(
            cursor, 1, debut, fin
        )

        self.assertFalse(resultat)

    # RG2 : durée autorisée entre 1 et 8 heures
    def test_duree_superieure_a_8_heures_refusee(self):
        debut = (datetime.now() + timedelta(days=5)).replace(
            hour=9, minute=0, second=0, microsecond=0
        )
        fin = debut + timedelta(hours=9)

        valide, message = verifier_dates(debut, fin)

        self.assertFalse(valide)

    # RG2 : horaires autorisés
    def test_debut_avant_7h_refuse(self):
        debut = (datetime.now() + timedelta(days=5)).replace(
            hour=6, minute=0, second=0, microsecond=0
        )
        fin = debut + timedelta(hours=2)

        valide, message = verifier_dates(debut, fin)

        self.assertFalse(valide)

    # RG3 : réservation dans le passé refusée
    def test_date_passee_refusee(self):
        debut = datetime.now() - timedelta(days=1)
        fin = debut + timedelta(hours=2)

        valide, message = verifier_dates(debut, fin)

        self.assertFalse(valide)

    # RG3 : réservation au-delà de 60 jours refusée
    def test_date_trop_lointaine_refusee(self):
        debut = (datetime.now() + timedelta(days=61)).replace(
            hour=9, minute=0, second=0, microsecond=0
        )
        fin = debut + timedelta(hours=2)

        valide, message = verifier_dates(debut, fin)

        self.assertFalse(valide)

    # Vérifier une réservation valide
    def test_reservation_valide(self):
        debut = (datetime.now() + timedelta(days=5)).replace(
            hour=9, minute=0, second=0, microsecond=0
        )
        fin = debut + timedelta(hours=2)

        valide, message = verifier_dates(debut, fin)

        self.assertTrue(valide)


if __name__ == "__main__":
    unittest.main(verbosity=2)

    def test_fin_apres_22h_refusee(self):
        debut = datetime.now() + timedelta(days=2)
        debut = debut.replace(hour=21, minute=0, second=0, microsecond=0)
        fin = debut + timedelta(hours=1, minutes=30)

        valide, message = verifier_dates(debut, fin)
        self.assertFalse(valide)

    def test_reservation_traversant_minuit_refusee(self):
        debut = datetime.now() + timedelta(days=2)
        debut = debut.replace(hour=21, minute=0, second=0, microsecond=0)
        fin = debut + timedelta(hours=4)

        valide, message = verifier_dates(debut, fin)
        self.assertFalse(valide)