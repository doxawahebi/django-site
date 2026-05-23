from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from lotto.views import SignUpView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/signup/', SignUpView.as_view(), name='signup'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('lotto/', include('lotto.urls')),
    path('', RedirectView.as_view(url='/lotto/', permanent=False)),
]
