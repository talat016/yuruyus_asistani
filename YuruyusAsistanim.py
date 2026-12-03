import flet as ft
import json
import os
from datetime import datetime

DOSYA_ADI = "yuruyus_verileri.json"

def verileri_yukle():
    if os.path.exists(DOSYA_ADI):
        with open(DOSYA_ADI, "r", encoding="utf-8") as dosya:
            veri = json.load(dosya)
            if isinstance(veri, list):
                return {"son_kilo": 75.0, "kayitlar": veri}
            return veri
    return {"son_kilo": 75.0, "kayitlar": []}

def veri_kaydet(tarih, adim, kilo, mesafe_km, kalori):
    veri = verileri_yukle()
    veri["son_kilo"] = kilo
    
    yeni_kayit = {
        "tarih": tarih,
        "adim": adim,
        "kilo": kilo,
        "mesafe": round(mesafe_km, 2),
        "kalori": round(kalori, 1)
    }
    veri["kayitlar"].insert(0, yeni_kayit)
    
    with open(DOSYA_ADI, "w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, ensure_ascii=False, indent=4)

def main(page: ft.Page):
    page.title = "Yürüyüş Asistanım"
    page.window.width = 430
    page.window.height = 731
    page.window.maximizable = False
    # page.scroll = "auto"
    page.scroll = ft.ScrollMode.HIDDEN

    
    # Telefonun üst bildirim çubuğunun (saat/pil) altında kalmaması için üstten boşluk
    page.padding = ft.Padding.only(top=70, left=15, right=15, bottom=5)


    mevcut_veri = verileri_yukle()

    # Başlık soldan sağa tam ortalı
    baslik = ft.Container(
        content=ft.Text(value="🚶‍♂️ Yürüyüş Asistanım", size=20, weight="bold"),
        alignment=ft.Alignment(0, 0)
    )
    
    # Genel özet kartı
    ozet_metni = ft.Text(value="", size=11, weight="bold", text_align=ft.TextAlign.CENTER)
    ozet_karti = ft.Container(
        content=ozet_metni,
        padding=10,
        border_radius=8,
        bgcolor="#F0F4F8",
        alignment=ft.Alignment(0, 0)
    )

    adim_kutusu = ft.TextField(label="Adım sayısı", keyboard_type=ft.KeyboardType.NUMBER, expand=True)
    kilo_kutusu = ft.TextField(
        label="Kilonuz (kg)", 
        value=str(mevcut_veri["son_kilo"]), 
        keyboard_type=ft.KeyboardType.NUMBER, 
        width=120
    )
    giris_satiri = ft.Row(controls=[adim_kutusu, kilo_kutusu])

    sonuc_yazisi = ft.Container(
        content=ft.Text(value="Henüz hesaplama yapılmadı.", size=14, text_align=ft.TextAlign.CENTER),
        alignment=ft.Alignment(0, 0)
    )
    
    gecmis_listesi = ft.Column(spacing=4)  # Satırlar arası boşluğu 6'dan 4'e çektik

    def listeyi_guncelle():
        gecmis_listesi.controls.clear()
        veri = verileri_yukle()
        kayitlar = veri["kayitlar"]
        
        if not kayitlar:
            ozet_metni.value = "📊 Henüz özetlenecek veri bulunmuyor."
            gecmis_listesi.controls.append(
                ft.Container(content=ft.Text("Henüz kayıtlı yürüyüş yok.", italic=True), alignment=ft.Alignment(0, 0))
            )
        else:
            toplam_adim = sum(k["adim"] for k in kayitlar)
            toplam_km = sum(k.get("mesafe", 0) for k in kayitlar)
            ort_adim = int(toplam_adim / len(kayitlar))
            ozet_metni.value = f"📊 TOPLAM: {toplam_adim:,} adım  |  {toplam_km:.1f} km\n🎯 GÜNLÜK ORTALAMA: {ort_adim:,} adım ({len(kayitlar)} gün)"
            for kayit in kayitlar[:7]:
                mesafe = kayit.get("mesafe", 0)
                
                tarih_satiri = ft.Container(
                    content=ft.Text(f"📅 {kayit['tarih']}", size=12, weight="bold", color="#334155"),
                    alignment=ft.Alignment(0, 0)
                )
                
                detay_metni = f"👟{kayit['adim']:>7} adım | 📍{mesafe:>6.2f} km | 🔥{kayit['kalori']:>6.1f} kcal"
                detay_satiri = ft.Container(
                    content=ft.Text(detay_metni, size=12, font_family="monospace"),
                    alignment=ft.Alignment(0, 0)
                )
                
                gecmis_listesi.controls.append(ft.Column(controls=[tarih_satiri, detay_satiri], spacing=1))
                gecmis_listesi.controls.append(ft.Divider(height=1, color="#E2E8F0"))


    def hesapla_tiklandi(e):
        metin_nesnesi = sonuc_yazisi.content
        try:
            adim = int(adim_kutusu.value)
            kilo = float(kilo_kutusu.value.replace(",", "."))
            
            if adim < 0 or kilo <= 0:
                metin_nesnesi.value = "⚠️ Adım ve kilo değerleri sıfırdan büyük olmalı!"
                metin_nesnesi.color = "orange"
            elif adim == 0:
                metin_nesnesi.value = "🛋️ Henüz koltuktan kalkmamışsın! Haydi biraz hareket edelim."
                metin_nesnesi.color = "blue"
            else:
                mesafe_km = (adim * 0.75) / 1000
                kalori = adim * kilo * 0.0005
                
                metin_nesnesi.value = f"🔥 {mesafe_km:.2f} km yürüdün ve yaklaşık {kalori:.1f} kalori yaktın!"
                metin_nesnesi.color = "green"
                
                simdi = datetime.now().strftime("%d.%m.%Y %H:%M")
                veri_kaydet(simdi, adim, kilo, mesafe_km, kalori)
                
                adim_kutusu.value = ""
                listeyi_guncelle()
                
        except ValueError:
            metin_nesnesi.value = "⚠️ Lütfen adım ve kilo kutularına geçerli sayılar girin!"
            metin_nesnesi.color = "red"
            
        page.update()

    adim_kutusu.on_submit = hesapla_tiklandi
    kilo_kutusu.on_submit = hesapla_tiklandi
    
    # Hesapla ve Kaydet butonu soldan sağa tam ortalı
    buton_satiri = ft.Row(
        controls=[
            ft.Button(
                content="Hesapla ve Kaydet", 
                on_click=hesapla_tiklandi,
                width=220,
                height=45
            )
        ],
        alignment=ft.MainAxisAlignment.CENTER
    )

    listeyi_guncelle()

        
    page.add(
        baslik,
        ozet_karti,
        giris_satiri,
        buton_satiri,
        sonuc_yazisi,
        # ft.Divider(),, standart 16 pixel
        ft.Divider(height=4),
        ft.Container(
        content=ft.Text("📜 Son Kayıtlarım (Son 7)", size=13, weight="bold", color="#475569"),
        alignment=ft.Alignment(0, 0)
                
        ),
        
        gecmis_listesi,
        # --- 7. GÜNÜN HEMEN ALTINDAKİ ZARİF İMZA ALANI ---
        ft.Divider(height=6, color="#bcbfc4"),
        ft.Container(
            content=ft.Text(
                "💻 Python | Google AI | talat16@gmail.com  •  v1.1",
                size=9,
                italic=True,
                color="#64748b",
                text_align=ft.TextAlign.CENTER
            ),
            alignment=ft.Alignment(0, 0),
            padding=ft.Padding.only(top=2, bottom=5)
        )
    )

   

ft.run(main)


# Talat Oral
# Kasım | 2026
# ht16htt@gmail.com
