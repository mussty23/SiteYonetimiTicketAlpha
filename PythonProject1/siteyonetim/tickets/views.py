from django.shortcuts import render, redirect, get_object_or_404
from .models import Ticket, Profile
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Count


# 1. KAYIT OLMA EKRANI (Yeni)
def register(request):
    if request.method == "POST":
        # Form verilerini al
        kullanici_adi = request.POST['username']
        sifre = request.POST['password']
        ad_soyad = request.POST['fullname']
        blok = request.POST['block']
        daire = request.POST['apartment']

        # 1. Kullanıcıyı oluştur (Standart Django User)
        user = User.objects.create_user(username=kullanici_adi, password=sifre)

        # 2. Profili oluştur (Ek Bilgiler)
        Profile.objects.create(user=user, full_name=ad_soyad, block_no=blok, apartment_no=daire)

        # 3. Otomatik giriş yap ve listeye gönder
        login(request, user)
        return redirect('ticket_list')

    return render(request, 'tickets/register.html')


def user_login(request):
    if request.method == 'POST':
        kullanici_adi = request.POST['username']
        sifre = request.POST['password']

        user = authenticate(request, username=kullanici_adi, password=sifre)

        if user is not None:
            login(request, user)
            return redirect('ticket_list')  # Başarılıysa listeye git
        else:
            messages.error(request, "Kullanıcı adı veya şifre hatalı!")
            return redirect('login')  # Hatalıysa sayfayı yenile

    return render(request, 'tickets/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')  # Çıkış yapınca giriş ekranına at


# 2. YENİ TALEP OLUŞTURMA (Sadece giriş yapanlar)
@login_required(login_url='/register/')
def create_ticket(request):
    if request.method == 'POST':
        Ticket.objects.create(
            owner=request.user,  # Otomatik olarak giriş yapan kişi
            category=request.POST.get('category'),
            description=request.POST.get('description'),
            photo=request.FILES.get('photo')
        )
        return redirect('ticket_list')

    return render(request, 'tickets/create_ticket.html')


# 3. TALEP LİSTESİ (Hem Kullanıcı Hem Yönetici Görür)
@login_required(login_url='/register/')
def ticket_list(request):
    # Eğer Süper Kullanıcı (Yönetici) ise HEPSİNİ görsün
    if request.user.is_superuser:
        tickets = Ticket.objects.all().order_by('-created_at')
    else:
        # Normalse SADECE KENDİ taleplerini görsün
        tickets = Ticket.objects.filter(owner=request.user).order_by('-created_at')

    return render(request, 'tickets/ticket_list.html', {'tickets': tickets})


# 4. DETAY VE YÖNETİM (Herkes detay görür, sadece yönetici işlem yapar)
@login_required(login_url='/register/')
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    if request.method == "POST":
        # Sadece yönetici işlem yapabilsin kontrolü
        if request.user.is_superuser:
            new_status = request.POST.get('status')
            ticket.status = new_status
            ticket.solution_note = request.POST.get('note')

            if new_status == 'Cozuldu' and not ticket.resolved_at:
                ticket.resolved_at = timezone.now()
            ticket.save()
            return redirect('ticket_list')

    return render(request, 'tickets/ticket_detail.html', {'ticket': ticket})


# 5. DASHBOARD (Sadece Yönetici)
# views.py dosyasının en üstünde şu import'un olduğundan emin ol:
from django.db.models import Count


# ... diğer fonksiyonlar ...

@login_required(login_url='/')  # Giriş zorunlu
def dashboard(request):
    # Sadece yönetici girebilir kontrolü
    if not request.user.is_superuser:
        return redirect('ticket_list')

    # 1. KART VERİLERİ (Sayılar)
    total = Ticket.objects.count()
    resolved = Ticket.objects.filter(status='Cozuldu').count()
    pending = Ticket.objects.exclude(status='Cozuldu').count()

    # 2. GRAFİK 1: KATEGORİ DAĞILIMI
    cat_data = Ticket.objects.values('category').annotate(total=Count('id'))
    cat_labels = [item['category'] for item in cat_data]
    cat_counts = [item['total'] for item in cat_data]

    # 3. GRAFİK 2: DURUM DAĞILIMI
    status_data = Ticket.objects.values('status').annotate(total=Count('id'))
    status_labels = [item['status'] for item in status_data]
    status_counts = [item['total'] for item in status_data]

    # 4. GRAFİK 3: BLOK ANALİZİ (GERÇEK VERİ!)
    # Ticket -> Owner (User) -> Profile -> block_no ilişkisini takip ediyoruz
    block_data = Ticket.objects.values('owner__profile__block_no').annotate(total=Count('id'))

    # Listeleri hazırlayalım
    block_labels = []
    block_counts = []

    for item in block_data:
        # Eğer admin panelinden profilsiz biri talep açtıysa 'Bilinmiyor' yazar
        blok_adi = item['owner__profile__block_no'] or "Bilinmiyor"
        block_labels.append(blok_adi)
        block_counts.append(item['total'])

    context = {
        'total': total,
        'resolved': resolved,
        'pending': pending,
        'cat_labels': cat_labels,
        'cat_counts': cat_counts,
        'status_labels': status_labels,
        'status_counts': status_counts,
        'block_labels': block_labels,
        'block_counts': block_counts
    }

    return render(request, 'tickets/dashboard.html', context)