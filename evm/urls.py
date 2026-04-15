"""
URL configuration for evm project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from voting import views
import voting.views as ev

from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('calculate/',ev.calculate),
    path('maketable/',ev.maketable),
    path('voteadmin/',ev.control_view, name="control"),
    path('recordvote/<int:id>/',ev.recordvote,name="recordvote"),
    path('', ev.display_view, name='display'),
    path('voteadmin/delete/<int:id>/', ev.deletecandidate, name='delete'),
    path('voteadmin/edit/<int:id>/', ev.editcandidate,name='edit'),
    path('get_vvpat/',ev.get_vvpat, name='get_vvpat'),
    path('vvpat-display/', ev.vvpat_display, name='vvpat_display'),
    path('api/check-status/', views.check_machine_status, name='check_status'),
]

# NEW: Add this to the end of the file
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)