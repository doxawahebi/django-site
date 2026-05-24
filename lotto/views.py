import datetime
import random

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView

from .models import LottoRound, Ticket
from .utils import calculate_rank


class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('login')


def index(request):
    return render(request, 'lotto/index.html')


@login_required
def buy_ticket(request):
    if request.method == 'POST':
        try:
            nums = [int(request.POST[f'num{i}']) for i in range(1, 7)]
        except (KeyError, ValueError):
            messages.error(request, 'Please fill in all 6 numbers.')
            return render(request, 'lotto/buy.html')

        if len(set(nums)) != 6 or not all(1 <= n <= 45 for n in nums):
            messages.error(request, 'Numbers must be 6 unique integers between 1 and 45.')
            return render(request, 'lotto/buy.html')

        active_round = LottoRound.objects.filter(is_drawn=False).order_by('-round_number').first()
        if active_round is None:
            messages.error(request, 'No active round. Please wait for the next round to open.')
            return render(request, 'lotto/buy.html')

        is_auto = request.POST.get('is_auto') == '1'
        Ticket.objects.create(
            user=request.user,
            round=active_round,
            num1=nums[0], num2=nums[1], num3=nums[2],
            num4=nums[3], num5=nums[4], num6=nums[5],
            is_auto=is_auto,
        )
        messages.success(request, 'Ticket purchased successfully!')
        return redirect('lotto:my_tickets')

    return render(request, 'lotto/buy.html')


@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(user=request.user).select_related('round').order_by('-purchased_at')
    return render(request, 'lotto/my_tickets.html', {'tickets': tickets})


def results(request):
    drawn_rounds = LottoRound.objects.filter(is_drawn=True).order_by('-round_number')
    return render(request, 'lotto/results.html', {'drawn_rounds': drawn_rounds})


def result_detail(request, round_number):
    lotto_round = get_object_or_404(LottoRound, round_number=round_number, is_drawn=True)
    user_tickets = None
    if request.user.is_authenticated:
        user_tickets = Ticket.objects.filter(user=request.user, round=lotto_round)
    return render(request, 'lotto/result_detail.html', {
        'round': lotto_round,
        'user_tickets': user_tickets,
    })


@staff_member_required(login_url='/accounts/login/')
def admin_create_round(request):
    if request.method == 'POST':
        try:
            round_number = int(request.POST['round_number'])
            draw_date_str = request.POST.get('draw_date', '')
            draw_date = timezone.make_aware(datetime.datetime.fromisoformat(draw_date_str))
        except (KeyError, ValueError, TypeError):
            messages.error(request, 'Invalid input. Please check round number and date.')
            return redirect('lotto:admin_create_round')

        if LottoRound.objects.filter(round_number=round_number).exists():
            messages.error(request, f'Round {round_number} already exists.')
            return redirect('lotto:admin_create_round')

        LottoRound.objects.create(
            round_number=round_number,
            draw_date=draw_date,
            num1=0, num2=0, num3=0, num4=0, num5=0, num6=0,
            bonus_num=0,
            is_drawn=False,
        )
        messages.success(request, f'Round {round_number} created successfully.')
        return redirect('lotto:admin_draw')

    last = LottoRound.objects.order_by('-round_number').first()
    next_round = (last.round_number + 1) if last else 1
    now_local = timezone.localtime(timezone.now()).strftime('%Y-%m-%dT%H:%M')
    return render(request, 'lotto/admin_create_round.html', {
        'next_round': next_round,
        'now_local': now_local,
    })


@staff_member_required(login_url='/accounts/login/')
def admin_draw(request):
    open_round = LottoRound.objects.filter(is_drawn=False).order_by('-round_number').first()

    if request.method == 'POST':
        if open_round is None:
            messages.error(request, 'No active round to draw.')
            return redirect('lotto:admin_draw')

        if request.POST.get('manual_input') == '1':
            try:
                winning_nums = [int(request.POST[f'win{i}']) for i in range(1, 7)]
                bonus_num = int(request.POST['bonus'])
            except (KeyError, ValueError):
                messages.error(request, 'Please fill in all 6 winning numbers and the bonus number.')
                return redirect('lotto:admin_draw')

            all_nums = winning_nums + [bonus_num]
            if (len(set(winning_nums)) != 6
                    or not all(1 <= n <= 45 for n in all_nums)
                    or bonus_num in winning_nums):
                messages.error(request, 'Numbers must be 7 unique integers between 1 and 45.')
                return redirect('lotto:admin_draw')
        else:
            winning_nums = random.sample(range(1, 46), 6)
            bonus_num = random.choice([n for n in range(1, 46) if n not in winning_nums])

        open_round.num1, open_round.num2, open_round.num3 = winning_nums[0], winning_nums[1], winning_nums[2]
        open_round.num4, open_round.num5, open_round.num6 = winning_nums[3], winning_nums[4], winning_nums[5]
        open_round.bonus_num = bonus_num
        open_round.is_drawn = True
        open_round.save()

        tickets = Ticket.objects.filter(round=open_round)
        for ticket in tickets:
            ticket_nums = [ticket.num1, ticket.num2, ticket.num3,
                           ticket.num4, ticket.num5, ticket.num6]
            ticket.rank = calculate_rank(ticket_nums, winning_nums, bonus_num)
        Ticket.objects.bulk_update(tickets, ['rank'])

        messages.success(request, f'Round {open_round.round_number} draw completed successfully.')
        return redirect('lotto:admin_draw')

    return render(request, 'lotto/admin_draw.html', {'open_round': open_round})


@staff_member_required(login_url='/accounts/login/')
def admin_sales(request):
    round_filter = request.GET.get('round', '')
    tickets = Ticket.objects.select_related('user', 'round').order_by('-round__round_number', '-purchased_at')
    if round_filter:
        tickets = tickets.filter(round__round_number=round_filter)
    rounds = LottoRound.objects.order_by('-round_number')
    return render(request, 'lotto/admin_sales.html', {
        'tickets': tickets,
        'rounds': rounds,
        'round_filter': round_filter,
    })
