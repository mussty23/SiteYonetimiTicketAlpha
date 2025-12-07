import pandas as pd
from datetime import datetime
import time


# --- 1. VERİ YAPILARI (VARLIKLAR) ---

class User:
    def __init__(self, uid, name, role, block=None, apartment=None):
        self.uid = uid
        self.name = name
        self.role = role  # Resident, Admin, Staff
        # Sadece sakinler için blok/daire bilgisi [cite: 9]
        self.block = block
        self.apartment = apartment


class Ticket:
    def __init__(self, tid, owner, category, description, photo_path):
        self.id = tid
        self.owner = owner  # Talep Oluşturma: Site sakini [cite: 14]
        self.block = owner.block  # Bilgiler otomatiktir [cite: 14]
        self.apartment = owner.apartment
        self.category = category
        self.description = description
        self.photo_path = photo_path  # Varsa fotoğraf [cite: 15]

        self.status = "Yeni"  # Talep Durumları [cite: 11]
        self.assigned_to = None
        self.solution_note = ""
        self.rating = None

        self.created_at = datetime.now()
        self.resolved_at = None


# --- 2. SİSTEM YÖNETİCİSİ (İŞ AKIŞI MOTORU) ---

class ManagementSystem:
    def __init__(self):
        self.users = []
        self.tickets = []
        self.ticket_counter = 1
        self.current_user = None  # Şu an sistemi kim kullanıyor?

        # Başlangıç Verileri (Dummy Data)
        self.seed_data()

    def seed_data(self):
        # Aktörler [cite: 4]
        self.users.append(User(1, "Ahmet Yılmaz", "Resident", "A Blok", "5"))
        self.users.append(User(2, "Site Yöneticisi", "Admin"))
        self.users.append(User(3, "Mehmet Usta", "Staff"))  # Teknik
        self.users.append(User(4, "Ayşe Temiz", "Staff"))  # Temizlik

    def login(self, user_id):
        user = next((u for u in self.users if u.uid == user_id), None)
        if user:
            self.current_user = user
            print(f"\n---> Giriş Yapıldı: {user.name} ({user.role})")
            return True
        print("Kullanıcı bulunamadı!")
        return False

    # --- İŞ AKIŞI FONKSİYONLARI ---

    def flow_create_ticket(self):
        """ADIM 1: Talep Oluşturma [cite: 14, 15]"""
        print("\n--- YENİ TALEP OLUŞTURMA ---")
        print(f"Konum: {self.current_user.block}, Daire: {self.current_user.apartment} (Otomatik Seçildi)")

        print("Kategoriler: [1] Arıza, [2] Temizlik, [3] Güvenlik")
        cat_choice = input("Kategori Seçimi (1-3): ")
        categories = {"1": "Arıza", "2": "Temizlik", "3": "Güvenlik"}
        category = categories.get(cat_choice, "Genel")

        desc = input("Açıklama giriniz: ")
        photo = input("Fotoğraf dosya yolu (Varsa): ")

        new_ticket = Ticket(self.ticket_counter, self.current_user, category, desc, photo)
        self.tickets.append(new_ticket)
        self.ticket_counter += 1
        print(f"✅ Talep #{new_ticket.id} oluşturuldu ve havuza düştü.")

    def flow_triage(self):
        """ADIM 2: Triyaj ve Atama (GÜNCELLENMİŞ)"""
        print("\n--- YÖNETİCİ HAVUZU (TRİYAJ) ---")
        new_tickets = [t for t in self.tickets if t.status == "Yeni"]

        if not new_tickets:
            print("Bekleyen yeni talep yok.")
            return

        for t in new_tickets:
            print(f"ID: {t.id} | Konum: {t.block}/{t.apartment} | Kategori: {t.category}")
            print(f"Sorun: {t.description}")

            # Kullanıcı hatasını önlemek için döngü
            while True:
                do_assign = input(f"Talep #{t.id} atansın mı? (Evet: E / Hayır: H): ").lower()

                if do_assign == 'e':
                    # Personelleri listele
                    staffs = [u for u in self.users if u.role == 'Staff']
                    print("\n--- Personel Listesi ---")
                    for s in staffs:
                        print(f"[{s.uid}] {s.name}")

                    try:
                        staff_id = int(input("Atanacak Personel ID giriniz: "))
                        selected_staff = next((s for s in staffs if s.uid == staff_id), None)

                        if selected_staff:
                            t.assigned_to = selected_staff
                            t.status = "İşlemde"
                            print(f"✅ Talep #{t.id}, {selected_staff.name} kişisine BAŞARIYLA atandı.\n")
                            break  # While döngüsünden çık, sıradaki talebe geç
                        else:
                            print("❌ HATA: Geçersiz personel ID! Tekrar deneyin.")
                    except ValueError:
                        print("❌ HATA: Lütfen sayısal bir ID girin.")

                elif do_assign == 'h':
                    print(f"Talep #{t.id} atlanıyor.\n")
                    break  # Atamadan geç

                else:
                    print("⚠️  Hatalı giriş! Lütfen sadece 'E' veya 'H' harfini kullanın.")

    def flow_intervention(self):
        """ADIM 3: Müdahale ve Çözüm [cite: 18]"""
        print(f"\n--- {self.current_user.name} İŞ LİSTESİ ---")
        my_jobs = [t for t in self.tickets if t.assigned_to == self.current_user and t.status == "İşlemde"]

        if not my_jobs:
            print("Size atanmış bekleyen iş yok.")
            return

        for t in my_jobs:
            print(f"ID: {t.id} | Sorun: {t.description} ({t.block})")
            action = input("İşlem yapılsın mı? (Tamamla: T / Pas: P): ").lower()
            if action == 't':
                note = input("Çözüm notu giriniz: ")
                t.solution_note = note
                t.status = "Çözüldü"  # Sisteme çözüldü notu düşer [cite: 18]
                t.resolved_at = datetime.now()
                print(f"✅ Talep #{t.id} çözüldü olarak işaretlendi.")

    def flow_approval(self):
        """ADIM 4: Onay ve Geri Bildirim [cite: 19]"""
        # Kullanıcının kendi taleplerinden "Çözüldü" durumunda olanlar
        resolved_tickets = [t for t in self.tickets if t.owner == self.current_user and t.status == "Çözüldü"]

        if resolved_tickets:
            print(f"\n🔔 BİLDİRİM: {len(resolved_tickets)} adet çözülmüş talebiniz var!")
            for t in resolved_tickets:
                print(f"\nTalep #{t.id}: {t.description}")
                print(f"Personel Notu: {t.solution_note}")

                confirm = input("Sorunun giderildiğini onaylıyor musunuz? (E/H): ").lower()
                if confirm == 'e':
                    rating = int(input("Hizmete 1-5 arası puan veriniz: "))
                    t.rating = rating
                    t.status = "Kapandı"  # Yaşam döngüsü sonu
                    print("✅ Geri bildiriminiz alındı. Teşekkürler!")
                else:
                    print("❌ Talep yeniden işleme alınmak üzere yönetime iletildi (Simülasyon).")
        else:
            print("\nOnay bekleyen çözülmüş talebiniz yok.")

    def flow_reporting(self):
        """ADIM 5: Raporlama (Pandas) [cite: 20]"""
        print("\n--- ANALİZ RAPORU ---")
        if not self.tickets:
            print("Veri yok.")
            return

        data = []
        for t in self.tickets:
            data.append({
                'ID': t.id,
                'Kategori': t.category,
                'Blok': t.block,
                'Durum': t.status,
                'Personel': t.assigned_to.name if t.assigned_to else "Atanmadı",
                'Puan': t.rating if t.rating else "-"
            })

        df = pd.DataFrame(data)
        print(df.to_string(index=False))


# --- 3. ANA PROGRAM DÖNGÜSÜ ---

def main():
    sys = ManagementSystem()

    while True:
        print("\n" + "=" * 30)
        print(" SİTE YÖNETİM SİMÜLASYONU ")
        print("=" * 30)
        print("1. Site Sakini Olarak Giriş Yap (Ahmet)")
        print("2. Yönetici Olarak Giriş Yap")
        print("3. Personel Olarak Giriş Yap (Mehmet Usta)")
        print("4. Çıkış")

        choice = input("Seçiminiz: ")

        if choice == '1':
            if sys.login(1):  # Ahmet
                while True:
                    print("\n[Site Sakini Menüsü]")
                    print("1. Talep Oluştur")
                    print("2. Bildirimleri Kontrol Et (Onay)")
                    print("0. Ana Menü")
                    sub_c = input("Seçim: ")
                    if sub_c == '1':
                        sys.flow_create_ticket()
                    elif sub_c == '2':
                        sys.flow_approval()
                    elif sub_c == '0':
                        break

        elif choice == '2':
            if sys.login(2):  # Admin
                while True:
                    print("\n[Yönetici Menüsü]")
                    print("1. Havuzu Gör ve Ata (Triyaj)")
                    print("2. Raporları İncele")
                    print("0. Ana Menü")
                    sub_c = input("Seçim: ")
                    if sub_c == '1':
                        sys.flow_triage()
                    elif sub_c == '2':
                        sys.flow_reporting()
                    elif sub_c == '0':
                        break

        elif choice == '3':
            if sys.login(3):  # Mehmet Usta
                while True:
                    print("\n[Personel Menüsü]")
                    print("1. İş Listem ve Müdahale")
                    print("0. Ana Menü")
                    sub_c = input("Seçim: ")
                    if sub_c == '1':
                        sys.flow_intervention()
                    elif sub_c == '0':
                        break

        elif choice == '4':
            print("Sistem kapatılıyor...")
            break


if __name__ == "__main__":
    main()