from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from .models import LottoRound, Ticket


class LottoRoundModelTest(TestCase):
    def test_create_lotto_round(self):
        round = LottoRound.objects.create(
            round_number=1,
            draw_date=timezone.now(),
            num1=1, num2=2, num3=3, num4=4, num5=5, num6=6,
            bonus_num=7,
            is_drawn=True,
        )
        self.assertEqual(LottoRound.objects.count(), 1)
        self.assertEqual(str(round), "Round 1")
        self.assertTrue(round.is_drawn)


class TicketModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass')
        self.round = LottoRound.objects.create(
            round_number=1,
            draw_date=timezone.now(),
            num1=1, num2=2, num3=3, num4=4, num5=5, num6=6,
            bonus_num=7,
        )

    def test_create_ticket(self):
        ticket = Ticket.objects.create(
            user=self.user,
            round=self.round,
            num1=10, num2=20, num3=30, num4=40, num5=5, num6=6,
            is_auto=False,
        )
        self.assertEqual(Ticket.objects.count(), 1)
        self.assertIsNone(ticket.rank)
        self.assertFalse(ticket.is_auto)
        self.assertEqual(ticket.user, self.user)
        self.assertEqual(ticket.round, self.round)
