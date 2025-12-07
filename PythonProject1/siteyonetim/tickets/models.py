from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# 1. KULLANICI EK BİLGİLERİ (PROFİL)
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=100, verbose_name="Ad Soyad")
    block_no = models.CharField(max_length=10, verbose_name="Blok No")
    apartment_no = models.CharField(max_length=10, verbose_name="Daire No")

    def __str__(self):
        return f"{self.user.username} Profili"


# 2. ŞİKAYET/TALEP MODELİ
class Ticket(models.Model):
    CATEGORY_CHOICES = [
        ('Ariza', 'Arıza'),
        ('Temizlik', 'Temizlik'),
        ('Guvenlik', 'Güvenlik'),
    ]
    STATUS_CHOICES = [
        ('Yeni', 'Yeni'),
        ('Islemde', 'İşlemde'),
        ('Cozuldu', 'Çözüldü'),
    ]

    # Şikayeti açan kayıtlı kullanıcı (User tablosuna bağlı)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    description = models.TextField(verbose_name="Sorun Açıklaması")
    photo = models.ImageField(upload_to='ticket_photos/', blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    # Yönetim kısmı
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='assigned_jobs')
    solution_note = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Yeni')

    def __str__(self):
        return f"Talep #{self.id} - {self.category}"