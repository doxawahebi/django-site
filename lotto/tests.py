from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from .models import LottoRound, Ticket
from .utils import calculate_rank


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


class RankCalculationTest(TestCase):
    def setUp(self):
        self.winning = [1, 2, 3, 4, 5, 6]
        self.bonus = 7

    def test_rank1_all_six_match(self):
        self.assertEqual(calculate_rank([1, 2, 3, 4, 5, 6], self.winning, self.bonus), 1)

    def test_rank2_five_plus_bonus(self):
        self.assertEqual(calculate_rank([1, 2, 3, 4, 5, 7], self.winning, self.bonus), 2)

    def test_rank3_five_match(self):
        self.assertEqual(calculate_rank([1, 2, 3, 4, 5, 9], self.winning, self.bonus), 3)

    def test_rank4_four_match(self):
        self.assertEqual(calculate_rank([1, 2, 3, 4, 8, 9], self.winning, self.bonus), 4)

    def test_rank5_three_match(self):
        self.assertEqual(calculate_rank([1, 2, 3, 8, 9, 10], self.winning, self.bonus), 5)

    def test_rank0_no_match(self):
        self.assertEqual(calculate_rank([8, 9, 10, 11, 12, 13], self.winning, self.bonus), 0)

    def test_rank0_two_match(self):
        self.assertEqual(calculate_rank([1, 2, 8, 9, 10, 11], self.winning, self.bonus), 0)


class ResultViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='viewer', password='Complexpass123!')
        self.round = LottoRound.objects.create(
            round_number=1,
            draw_date=timezone.now(),
            num1=1, num2=2, num3=3, num4=4, num5=5, num6=6,
            bonus_num=7,
            is_drawn=True,
        )
        self.ticket = Ticket.objects.create(
            user=self.user, round=self.round,
            num1=1, num2=2, num3=3, num4=4, num5=5, num6=6,
            is_auto=False, rank=1,
        )

    def test_results_page_lists_drawn_rounds(self):
        response = self.client.get('/lotto/results/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Round 1')

    def test_result_detail_shows_winning_numbers(self):
        response = self.client.get('/lotto/results/1/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '1 2 3 4 5 6')

    def test_result_detail_shows_user_ticket_rank(self):
        self.client.login(username='viewer', password='Complexpass123!')
        response = self.client.get('/lotto/results/1/')
        self.assertContains(response, 'Rank 1')


class AdminDrawTest(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username='admin', password='Complexpass123!', is_staff=True
        )
        self.user = User.objects.create_user(username='player', password='Complexpass123!')
        self.round = LottoRound.objects.create(
            round_number=1,
            draw_date=timezone.now(),
            num1=0, num2=0, num3=0, num4=0, num5=0, num6=0,
            bonus_num=0,
            is_drawn=False,
        )
        self.ticket = Ticket.objects.create(
            user=self.user, round=self.round,
            num1=1, num2=2, num3=3, num4=4, num5=5, num6=6,
            is_auto=False,
        )
        self.client.login(username='admin', password='Complexpass123!')

    def test_draw_sets_is_drawn(self):
        self.client.post('/lotto/admin/draw/')
        self.round.refresh_from_db()
        self.assertTrue(self.round.is_drawn)

    def test_draw_sets_winning_numbers(self):
        self.client.post('/lotto/admin/draw/')
        self.round.refresh_from_db()
        nums = [self.round.num1, self.round.num2, self.round.num3,
                self.round.num4, self.round.num5, self.round.num6]
        self.assertEqual(len(set(nums)), 6)
        self.assertTrue(all(1 <= n <= 45 for n in nums))
        self.assertNotIn(self.round.bonus_num, nums)

    def test_draw_updates_ticket_ranks(self):
        self.client.post('/lotto/admin/draw/')
        self.ticket.refresh_from_db()
        self.assertIsNotNone(self.ticket.rank)
        self.assertIn(self.ticket.rank, range(0, 6))

    def test_sales_view_shows_tickets(self):
        response = self.client.get('/lotto/admin/sales/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'player')

    def test_sales_view_filters_by_round(self):
        response = self.client.get('/lotto/admin/sales/?round=1')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'player')

    def test_non_staff_cannot_access_draw(self):
        self.client.login(username='player', password='Complexpass123!')
        response = self.client.get('/lotto/admin/draw/')
        self.assertNotEqual(response.status_code, 200)

    def test_draw_generates_numbers_server_side(self):
        # Winning numbers must be set by server at draw time, not taken from any preview
        self.client.post('/lotto/admin/draw/')
        self.round.refresh_from_db()
        nums = [self.round.num1, self.round.num2, self.round.num3,
                self.round.num4, self.round.num5, self.round.num6]
        self.assertTrue(all(1 <= n <= 45 for n in nums))
        self.assertEqual(len(set(nums)), 6)
        self.assertNotIn(self.round.bonus_num, nums)


class AdminCreateRoundTest(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username='admin', password='Complexpass123!', is_staff=True
        )
        self.client.login(username='admin', password='Complexpass123!')

    def test_create_round_page_loads(self):
        response = self.client.get('/lotto/admin/create-round/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'autoRoundNumber')

    def test_create_round_suggests_next_sequential_number(self):
        LottoRound.objects.create(
            round_number=5, draw_date=timezone.now(),
            num1=0, num2=0, num3=0, num4=0, num5=0, num6=0,
            bonus_num=0, is_drawn=False,
        )
        response = self.client.get('/lotto/admin/create-round/')
        self.assertContains(response, '6')

    def test_create_round_post_creates_round(self):
        from django.utils.timezone import now
        draw_dt = now().strftime('%Y-%m-%dT%H:%M')
        response = self.client.post('/lotto/admin/create-round/', {
            'round_number': 10,
            'draw_date': draw_dt,
        })
        self.assertRedirects(response, '/lotto/admin/draw/')
        self.assertTrue(LottoRound.objects.filter(round_number=10, is_drawn=False).exists())

    def test_create_round_rejects_duplicate_number(self):
        LottoRound.objects.create(
            round_number=3, draw_date=timezone.now(),
            num1=0, num2=0, num3=0, num4=0, num5=0, num6=0,
            bonus_num=0, is_drawn=False,
        )
        from django.utils.timezone import now
        response = self.client.post('/lotto/admin/create-round/', {
            'round_number': 3,
            'draw_date': now().strftime('%Y-%m-%dT%H:%M'),
        })
        self.assertEqual(LottoRound.objects.filter(round_number=3).count(), 1)
