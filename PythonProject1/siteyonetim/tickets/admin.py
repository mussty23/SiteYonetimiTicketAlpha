from django.contrib import admin
from .models import Ticket

# Yönetici panelinde tabloyu özelleştiriyoruz
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'category', 'owner', 'status', 'assigned_to', 'created_at') # Tabloda görünecekler
    list_filter = ('status', 'category') # Sağ tarafa filtre ekle
    search_fields = ('description', 'owner__username') # Arama kutusu ekle

admin.site.register(Ticket, TicketAdmin)