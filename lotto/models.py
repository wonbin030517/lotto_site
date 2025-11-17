# Create your models here.
from django.db import models
from django.utils import timezone

class LottoDraw(models.Model):
    numbers = models.CharField(max_length=100)
    bonus = models.IntegerField()
    draw_date = models.DateTimeField('date drawn', default=timezone.now)

    def __str__(self):
        return f"추첨 ({self.id}) - {self.numbers} + {self.bonus}"

class LottoTicket(models.Model):
    numbers = models.CharField(max_length=100)
    purchase_date = models.DateTimeField('date purchased', default=timezone.now)
    draw = models.ForeignKey('LottoDraw', on_delete=models.SET_NULL, null=True, blank=True)
    rank = models.IntegerField(default=0)

    def __str__(self):
        if self.draw:
            return f"Ticket {self.id} (Draw {self.draw.id} / Rank: {self.rank})"
        else:
            return f"Ticket {self.id} (추첨 대기중)"
