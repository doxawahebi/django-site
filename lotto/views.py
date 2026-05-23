from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .models import LottoRound, Ticket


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
