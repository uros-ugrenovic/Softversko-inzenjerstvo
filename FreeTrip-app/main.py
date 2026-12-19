import os
os.environ["FLET_ALLOW_ORIGINS"] = "*"
os.environ["FLET_SECRET_KEY"] = "freetrip_tajni_kljuc_2026"

import math
import struct
import threading
import time
import wave
import flet as ft
import flet_audio as fta
from pocetna import prikazi_pocetnu
from poruke import prikazi_poruke
from omiljeno import prikazi_omiljeno
from profil import prikazi_profil
from baza import prebroj_neprocitane_poruke, dohvati_zadnju_neprocitanu_poruku
from prevodilac import aktiviraj_prevodilac

def main(page: ft.Page):
    PLAVA_GLAVNA = "#3E46D6"
    TIRKIZNA = "#29C7C9"
    POZADINA_EKRANA = "#F0F0F0"

    page.title = "FreeTrip"
    page.window.width = 390
    page.window.height = 844
    page.window.resizable = False
    page.padding = 0
    page.bgcolor = PLAVA_GLAVNA

    trenutni_tab = 0
    izabrana_kategorija = "sve"
    stanje_aplikacije = {"korisnik": None, "aktivni_sagovornik_id": None}
    stanje_aplikacije["jezik"] = "sr"
    aktiviraj_prevodilac(page, stanje_aplikacije)

    broj_neprocitanih = [0]
    zadnji_obavesteni_id = [0]
    tajmer_obavestenja = [None]

    zajednicki_file_picker = ft.FilePicker()
    page.services.append(zajednicki_file_picker)

    zvuk_obavestenja = fta.Audio(src="notifikacija.wav", autoplay=False)
    page.services.append(zvuk_obavestenja)

    tekst_gornjeg_obavestenja = ft.Text(
        "",
        size=13,
        weight=ft.FontWeight.BOLD,
        color="black",
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
        expand=True,
    )

    podaci_obavestenja = [None]

    def sakrij_gornje_obavestenje():
        if gornji_baner_obavestenja.visible:
            gornji_baner_obavestenja.visible = False
            try:
                page.update()
            except Exception:
                pass

    def klik_na_gornje_obavestenje(e):
        gornji_baner_obavestenja.visible = False
        if podaci_obavestenja[0]:
            sid, sime, sslika = podaci_obavestenja[0]
            otvori_cet_sa_korisnikom(sid, sime, sslika)
        else:
            page.update()

    gornji_baner_obavestenja = ft.Container(
        visible=False,
        top=10,
        left=14,
        right=14,
        height=44,
        bgcolor=TIRKIZNA,
        border=ft.Border.all(1.5, "black"),
        border_radius=22,
        padding=ft.Padding.symmetric(horizontal=16),
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=10,
            color="#50000000",
            offset=ft.Offset(0, 4),
        ),
        content=ft.GestureDetector(
            on_tap=klik_na_gornje_obavestenje,
            content=ft.Row(
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ft.Icons.CHAT_BUBBLE, color=PLAVA_GLAVNA, size=20),
                    tekst_gornjeg_obavestenja,
                ],
            ),
        ),
    )
    def prikazi_gornje_obavestenje(zadnja):
        podaci_obavestenja[0] = (
            zadnja["posiljalac_id"],
            zadnja["posiljalac_ime"],
            zadnja.get("posiljalac_slika"),
        )
        tekst_gornjeg_obavestenja.value = f"{zadnja['posiljalac_ime']}: {zadnja['tekst']}"
        gornji_baner_obavestenja.visible = True
        try:
            page.run_task(zvuk_obavestenja.play)
        except Exception:
            pass
        if tajmer_obavestenja[0]:
            tajmer_obavestenja[0].cancel()
        tajmer_obavestenja[0] = threading.Timer(3.5, sakrij_gornje_obavestenje)
        tajmer_obavestenja[0].daemon = True
        tajmer_obavestenja[0].start()

    def napravi_dugme_kategorije(ikona):
        return ft.Row(
            spacing=2,
            controls=[
                ft.Icon(ikona, color=TIRKIZNA, size=26),
                ft.Icon(ft.Icons.ARROW_DROP_DOWN, color=TIRKIZNA, size=26),
            ]
        )

    def osvezi_bedz_poruka():
        korisnik = stanje_aplikacije["korisnik"]
        novi_broj = prebroj_neprocitane_poruke(korisnik["id"]) if korisnik else 0
        if novi_broj != broj_neprocitanih[0]:
            broj_neprocitanih[0] = novi_broj
            osvezi_donji_meni()
            if novi_broj > 0 and korisnik:
                zadnja = dohvati_zadnju_neprocitanu_poruku(korisnik["id"])
                if zadnja and zadnja["id"] != zadnji_obavesteni_id[0]:
                    zadnji_obavesteni_id[0] = zadnja["id"]
                    if zadnja["posiljalac_id"] != stanje_aplikacije.get("aktivni_sagovornik_id"):
                        prikazi_gornje_obavestenje(zadnja)
            page.update()

    def postavi_vidljivost_menija(vidljiv: bool):
        donji_meni.visible = vidljiv
        sadrzaj_ekrana.padding = ft.Padding.only(bottom=60 if vidljiv else 0)
        page.update()

    def otvori_cet_sa_korisnikom(sagovornik_id, sagovornik_ime, sagovornik_slika=None):
        nonlocal trenutni_tab
        korisnik = stanje_aplikacije["korisnik"]
        if not korisnik or korisnik["id"] == sagovornik_id:
            return
        trenutni_tab = 1
        desna_akcija_zaglavlja.visible = False
        dugme_svi_oglasi_korisnika.visible = False
        sadrzaj_ekrana.content = prikazi_poruke(
            page,
            stanje_aplikacije,
            {"id": sagovornik_id, "ime": sagovornik_ime, "slika": sagovornik_slika},
            osvezi_bedz_poruka,
            postavi_vidljivost_menija,
            zajednicki_file_picker,
        )
        osvezi_donji_meni()
        page.update()

    def izaberi_kategoriju(nova_kategorija):
        nonlocal izabrana_kategorija
        izabrana_kategorija = nova_kategorija

        if nova_kategorija == "putovanje":
            nova_ikona = ft.Icons.DIRECTIONS_CAR
        elif nova_kategorija == "smestaj":
            nova_ikona = ft.Icons.LOCATION_ON
        else:
            nova_ikona = ft.Icons.LIST

        desna_akcija_zaglavlja.content = napravi_dugme_kategorije(nova_ikona)

        if trenutni_tab == 0:
            sadrzaj_ekrana.content = prikazi_pocetnu(page, nova_kategorija, stanje_aplikacije, otvori_cet_sa_korisnikom)

        page.update()
    desna_akcija_zaglavlja = ft.PopupMenuButton(
        tooltip="Izaberi kategoriju",
        bgcolor="#C4C4C4",
        content=napravi_dugme_kategorije(ft.Icons.LIST),
        items=[
            ft.PopupMenuItem(
                on_click=lambda e: izaberi_kategoriju("putovanje"),
                content=ft.Row(
                    spacing=12,
                    controls=[
                        ft.Icon(ft.Icons.DIRECTIONS_CAR, color=TIRKIZNA, size=26),
                        ft.Text("Putovanje", size=16, weight=ft.FontWeight.BOLD, color="black"),
                    ]
                )
            ),
            ft.PopupMenuItem(
                disabled=True,
                height=2,
                content=ft.Divider(height=1, thickness=1, color="black")
            ),
            ft.PopupMenuItem(
                on_click=lambda e: izaberi_kategoriju("smestaj"),
                content=ft.Row(
                    spacing=12,
                    controls=[
                        ft.Icon(ft.Icons.LOCATION_ON, color=TIRKIZNA, size=26),
                        ft.Text("Smeštaj", size=16, weight=ft.FontWeight.BOLD, color="black"),
                    ]
                )
            ),
            ft.PopupMenuItem(
                disabled=True,
                height=2,
                content=ft.Divider(height=1, thickness=1, color="black")
            ),
            ft.PopupMenuItem(
                on_click=lambda e: izaberi_kategoriju("sve"),
                content=ft.Row(
                    spacing=12,
                    controls=[
                        ft.Icon(ft.Icons.LIST, color=TIRKIZNA, size=26),
                        ft.Text("Svi oglasi", size=16, weight=ft.FontWeight.BOLD, color="black"),
                    ]
                )
            ),
        ]
    )

    dugme_svi_oglasi_korisnika = ft.GestureDetector(
        visible=False,
        content=ft.Text(
            "Svi oglasi korisnika",
            size=13,
            weight=ft.FontWeight.BOLD,
            color="white",
        ),
    )

    stanje_aplikacije["dugme_kategorija"] = desna_akcija_zaglavlja
    stanje_aplikacije["dugme_svi_oglasi"] = dugme_svi_oglasi_korisnika

    def promeni_jezik(e):
        stanje_aplikacije["jezik"] = "en" if stanje_aplikacije.get("jezik") == "sr" else "sr"
        oznaka_jezika.value = "EN" if stanje_aplikacije["jezik"] == "en" else "SR"
        promeni_tab(trenutni_tab)

    oznaka_jezika = ft.Text("SR", size=12, weight=ft.FontWeight.BOLD, color="black")

    dugme_jezik = ft.GestureDetector(
        on_tap=promeni_jezik,
        content=ft.Container(
            width=36,
            height=26,
            bgcolor=TIRKIZNA,
            border_radius=13,
            alignment=ft.Alignment(0, 0),
            content=oznaka_jezika,
        ),
    )

    zaglavlje = ft.Container(
        bgcolor=PLAVA_GLAVNA,
        height=60,
        padding=ft.Padding.symmetric(horizontal=15),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Text(
                            "FreeTrip",
                            color="white",
                            size=26,
                            weight=ft.FontWeight.BOLD,
                            italic=True,
                        ),
                        dugme_jezik,
                    ],
                ),
                ft.Row(
                    spacing=8,
                    controls=[
                        desna_akcija_zaglavlja,
                        dugme_svi_oglasi_korisnika,
                    ],
                ),
            ]
        )
    )

    sadrzaj_ekrana = ft.Container(
        expand=True,
        bgcolor=POZADINA_EKRANA,
        padding=ft.Padding.only(bottom=60),
        alignment=ft.Alignment(0, 0),
        content=prikazi_pocetnu(page, izabrana_kategorija, stanje_aplikacije, otvori_cet_sa_korisnikom)
    )

    def promeni_tab(indeks):
        nonlocal trenutni_tab
        trenutni_tab = indeks
        stanje_aplikacije["aktivni_sagovornik_id"] = None

        desna_akcija_zaglavlja.visible = (indeks == 0)
        dugme_svi_oglasi_korisnika.visible = False
        donji_meni.visible = True
        sadrzaj_ekrana.padding = ft.Padding.only(bottom=60)

        if indeks == 0:
            sadrzaj_ekrana.content = prikazi_pocetnu(page, izabrana_kategorija, stanje_aplikacije, otvori_cet_sa_korisnikom)
        elif indeks == 1:
            sadrzaj_ekrana.content = prikazi_poruke(page, stanje_aplikacije, None, osvezi_bedz_poruka, postavi_vidljivost_menija, zajednicki_file_picker)
        elif indeks == 2:
            sadrzaj_ekrana.content = prikazi_omiljeno(page, stanje_aplikacije, otvori_cet_sa_korisnikom)
        elif indeks == 3:
            sadrzaj_ekrana.content = prikazi_profil(page, stanje_aplikacije, postavi_vidljivost_menija)

        osvezi_donji_meni()
        page.update()

    def napravi_nav_ikonicu(ikona, indeks):
        je_aktivan = (trenutni_tab == indeks)
        sadrzaj_ikone = ft.Icon(ikona, color=TIRKIZNA, size=36)

        if indeks == 1 and broj_neprocitanih[0] > 0:
            sadrzaj_ikone = ft.Stack(
                width=46,
                height=40,
                alignment=ft.Alignment(0, 0),
                controls=[
                    ft.Icon(ikona, color=TIRKIZNA, size=36),
                    ft.Container(
                        right=0,
                        top=0,
                        width=20,
                        height=20,
                        bgcolor="red",
                        border_radius=10,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text(
                            str(broj_neprocitanih[0]),
                            size=11,
                            weight=ft.FontWeight.BOLD,
                            color="white",
                        ),
                    ),
                ],
            )

        return ft.Container(
            expand=True,
            content=ft.GestureDetector(
                on_tap=lambda e: promeni_tab(indeks),
                content=ft.Container(
                    height=88,
                    alignment=ft.Alignment(0, 0),
                    bgcolor=PLAVA_GLAVNA if je_aktivan else "transparent",
                    border_radius=ft.BorderRadius.only(top_left=47, top_right=47),
                    margin=ft.Margin.only(top=0 if je_aktivan else 28),
                    content=sadrzaj_ikone,
                )
            )
        )

    donji_meni_red = ft.Row(
        spacing=0,
        controls=[]
    )

    def osvezi_donji_meni():
        donji_meni_red.controls = [
            napravi_nav_ikonicu(ft.Icons.HOME, 0),
            napravi_nav_ikonicu(ft.Icons.CHAT_BUBBLE, 1),
            napravi_nav_ikonicu(ft.Icons.FAVORITE, 2),
            napravi_nav_ikonicu(ft.Icons.PERSON, 3),
        ]

    osvezi_donji_meni()

    donji_meni = ft.Container(
        bottom=0,
        left=0,
        right=0,
        height=88,
        content=ft.Stack(
            controls=[
                ft.Container(
                    bgcolor=PLAVA_GLAVNA,
                    height=60,
                    bottom=0,
                    left=0,
                    right=0,
                ),
                donji_meni_red
            ]
        )
    )

    def pozadinska_provera_notifikacija():
        while True:
            time.sleep(2)
            try:
                osvezi_bedz_poruka()
            except Exception:
                break

    threading.Thread(target=pozadinska_provera_notifikacija, daemon=True).start()

    page.add(
        ft.Stack(
            expand=True,
            controls=[
                ft.Column(
                    expand=True,
                    spacing=0,
                    controls=[
                        zaglavlje,
                        sadrzaj_ekrana,
                    ]
                ),
                donji_meni,
                gornji_baner_obavestenja,
            ]
        )
    )

def napravi_zvuk_notifikacije():
    os.makedirs("assets", exist_ok=True)
    putanja = os.path.join("assets", "notifikacija.wav")
    if os.path.exists(putanja):
        return
    frekvencija_uzorkovanja = 44100
    trajanje = 0.25
    broj_uzoraka = int(frekvencija_uzorkovanja * trajanje)
    with wave.open(putanja, "w") as wav_fajl:
        wav_fajl.setnchannels(1)
        wav_fajl.setsampwidth(2)
        wav_fajl.setframerate(frekvencija_uzorkovanja)
        for i in range(broj_uzoraka):
            t = i / frekvencija_uzorkovanja
            ton = 880.0 if t < 0.1 else 1174.66
            jacina = max(0.0, 1.0 - (t / trajanje))
            vrednost = int(32767.0 * 0.4 * jacina * math.sin(2.0 * math.pi * ton * t))
            wav_fajl.writeframes(struct.pack("<h", vrednost))

napravi_zvuk_notifikacije()
os.makedirs("uploads", exist_ok=True)
ft.run(main, view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=8550, upload_dir="uploads", assets_dir="assets")
