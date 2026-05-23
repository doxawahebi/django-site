from django.contrib.auth.models import User
from django.db import models


class LottoRound(models.Model):
    round_number = models.PositiveIntegerField(unique=True)
    draw_date = models.DateTimeField()
    num1 = models.IntegerField()
    num2 = models.IntegerField()
    num3 = models.IntegerField()
    num4 = models.IntegerField()
    num5 = models.IntegerField()
    num6 = models.IntegerField()
    bonus_num = models.IntegerField()
    is_drawn = models.BooleanField(default=False)

    def __str__(self):
        return f"Round {self.round_number}"


class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    round = models.ForeignKey(LottoRound, on_delete=models.CASCADE)
    num1 = models.IntegerField()
    num2 = models.IntegerField()
    num3 = models.IntegerField()
    num4 = models.IntegerField()
    num5 = models.IntegerField()
    num6 = models.IntegerField()
    is_auto = models.BooleanField()
    purchased_at = models.DateTimeField(auto_now_add=True)
    rank = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"Ticket #{self.pk} by {self.user} (Round {self.round.round_number})"
