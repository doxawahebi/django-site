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


class AuthTest(TestCase):
    def test_signup_creates_user(self):
        response = self.client.post('/accounts/signup/', {
            'username': 'newuser',
            'password1': 'Complexpass123!',
            'password2': 'Complexpass123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_establishes_session(self):
        User.objects.create_user(username='loginuser', password='Complexpass123!')
        response = self.client.post('/accounts/login/', {
            'username': 'loginuser',
            'password': 'Complexpass123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)


class TicketPurchaseTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer', password='Complexpass123!')
        self.round = LottoRound.objects.create(
            round_number=1,
            draw_date=timezone.now(),
            num1=0, num2=0, num3=0, num4=0, num5=0, num6=0,
            bonus_num=0,
            is_drawn=False,
        )
        self.client.login(username='buyer', password='Complexpass123!')

    def test_buy_manual_ticket(self):
        response = self.client.post('/lotto/buy/', {
            'num1': 1, 'num2': 2, 'num3': 3,
            'num4': 4, 'num5': 5, 'num6': 6,
            'is_auto': '0',
        })
        self.assertRedirects(response, '/lotto/my-tickets/')
        ticket = Ticket.objects.get(user=self.user)
        self.assertEqual([ticket.num1, ticket.num2, ticket.num3,
                          ticket.num4, ticket.num5, ticket.num6],
                         [1, 2, 3, 4, 5, 6])
        self.assertFalse(ticket.is_auto)

    def test_buy_auto_ticket_has_unique_numbers(self):
        # Simulate auto fill by posting 6 unique numbers with is_auto=1
        response = self.client.post('/lotto/buy/', {
            'num1': 7, 'num2': 14, 'num3': 21,
            'num4': 28, 'num5': 35, 'num6': 42,
            'is_auto': '1',
        })
        self.assertRedirects(response, '/lotto/my-tickets/')
        ticket = Ticket.objects.get(user=self.user)
        nums = [ticket.num1, ticket.num2, ticket.num3,
                ticket.num4, ticket.num5, ticket.num6]
        self.assertEqual(len(set(nums)), 6)
        self.assertTrue(ticket.is_auto)

    def test_buy_fails_with_duplicate_numbers(self):
        response = self.client.post('/lotto/buy/', {
            'num1': 1, 'num2': 1, 'num3': 3,
            'num4': 4, 'num5': 5, 'num6': 6,
            'is_auto': '0',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Ticket.objects.count(), 0)

    def test_buy_fails_with_no_active_round(self):
        self.round.is_drawn = True
        self.round.save()
        response = self.client.post('/lotto/buy/', {
            'num1': 1, 'num2': 2, 'num3': 3,
            'num4': 4, 'num5': 5, 'num6': 6,
            'is_auto': '0',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Ticket.objects.count(), 0)
