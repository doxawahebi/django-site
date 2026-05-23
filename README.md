# Lotto Site

A lottery web application built with Django, MySQL, NGINX, and Docker.

## Start

```bash
docker compose up -d
```

Visit `http://localhost`.

## Create a superuser

```bash
docker compose exec web python manage.py createsuperuser
```

## Create the first lotto round

**Via Django admin** — go to `http://localhost/admin/`, log in as superuser, then add a `LottoRound` with `is_drawn = False`.

**Via shell:**

```bash
docker compose exec web python manage.py shell
```

```python
from django.utils import timezone
from lotto.models import LottoRound

LottoRound.objects.create(
    round_number=1,
    draw_date=timezone.now(),
    num1=0, num2=0, num3=0, num4=0, num5=0, num6=0,
    bonus_num=0,
    is_drawn=False,
)
```

## Run tests

```bash
docker compose exec web python manage.py test lotto
```
