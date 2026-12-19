import flet as ft
from baza import azuriraj_profil, promeni_lozinku_u_bazi, obrisi_profil_u_bazi, sacuvaj_prijavu_problema
from slike_pomocnik import fajl_u_base64, bajtovi_u_base64, napravi_sliku_profila

def prikazi_podesavanje_profila(page: ft.Page, stanje_aplikacije: dict, vrati_na_profil, vrati_na_prijavu, postavi_vidljivost_menija=None):
    PLAVA_GLAVNA = "#3E46D6"
    TIRKIZNA = "#29C7C9"
    korisnik = stanje_aplikacije["korisnik"]
    je_admin = (korisnik.get("uloga") == "admin")
    izabrana_slika_b64 = korisnik.get("slika")
    file_picker = ft.FilePicker()

    glavni_kontejner = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=20, right=20, top=12, bottom=5),
    )

    def napravi_zaobljeno_polje(pocetni_tekst, hint, je_lozinka=False):
        tf = ft.TextField(
            value=pocetni_tekst,
            hint_text=hint,
            hint_style=ft.TextStyle(color="#888888", size=14, weight=ft.FontWeight.BOLD),
            text_style=ft.TextStyle(color="black", size=14, weight=ft.FontWeight.BOLD),
            border=ft.InputBorder.NONE,
            password=je_lozinka,
            can_reveal_password=je_lozinka,
            on_focus=lambda e: postavi_vidljivost_menija(False) if postavi_vidljivost_menija else None,
            on_blur=lambda e: postavi_vidljivost_menija(True) if postavi_vidljivost_menija else None,
        )
        okvir = ft.Container(
            height=44,
            border=ft.Border.all(1.5, "black"),
            border_radius=22,
            padding=ft.Padding.symmetric(horizontal=16),
            alignment=ft.Alignment(0, 0),
            content=tf,
        )
        return okvir, tf

    def otvori_dijalog_lozinke(e):
        poruka = ft.Text("", size=12, weight=ft.FontWeight.BOLD, color="red")
        tacka_jacine = ft.Container(width=12, height=12, bgcolor="black", border_radius=6, left=0, top=0)
        linija_jacine = ft.Stack(
            height=12,
            controls=[
                ft.Container(
                    height=6,
                    top=3,
                    left=0,
                    right=0,
                    border=ft.Border.all(1, "black"),
                    border_radius=3,
                ),
                tacka_jacine,
            ]
        )

        def proveri_jacinu(ev):
            loz = tf_nova.value or ""
            if len(loz) == 0:
                tacka_jacine.left = 0
            elif len(loz) < 5:
                tacka_jacine.left = 40
            elif len(loz) < 8:
                tacka_jacine.left = 135
            else:
                tacka_jacine.left = 235
            linija_jacine.update()

        okvir_trenutna, tf_trenutna = napravi_zaobljeno_polje("", "", True)
        okvir_nova, tf_nova = napravi_zaobljeno_polje("", "", True)
        tf_nova.on_change = proveri_jacinu
        okvir_ponovljena, tf_ponovljena = napravi_zaobljeno_polje("", "", True)

        def sacuvaj_lozinku(ev):
            if not tf_trenutna.value or not tf_nova.value:
                poruka.value = "Popunite sva polja."
                page.update()
                return
            if tf_nova.value != tf_ponovljena.value:
                poruka.value = "Nove lozinke se ne poklapaju."
                page.update()
                return
            uspeh, tekst = promeni_lozinku_u_bazi(korisnik["id"], tf_trenutna.value, tf_nova.value)
            if uspeh:
                page.pop_dialog()
            else:
                poruka.value = tekst
                page.update()

        dijalog = ft.AlertDialog(
            bgcolor="#F0F0F0",
            shape=ft.RoundedRectangleBorder(radius=0),
            content=ft.Container(
                width=290,
                content=ft.Column(
                    tight=True,
                    spacing=10,
                    controls=[
                        ft.Text("Trenutna lozinka", size=13, weight=ft.FontWeight.BOLD, color="black"),
                        okvir_trenutna,
                        ft.Text("Nova lozinka", size=13, weight=ft.FontWeight.BOLD, color="black"),
                        okvir_nova,
                        linija_jacine,
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Slaba", size=11, weight=ft.FontWeight.BOLD, color="black"),
                                ft.Text("Jaka", size=11, weight=ft.FontWeight.BOLD, color="black"),
                                ft.Text("Veoma jaka", size=11, weight=ft.FontWeight.BOLD, color="black"),
                            ]
                        ),
                        ft.Text("Ponovljena lozinka", size=13, weight=ft.FontWeight.BOLD, color="black"),
                        okvir_ponovljena,
                        poruka,
                        ft.Row(
                            alignment=ft.MainAxisAlignment.END,
                            controls=[
                                ft.GestureDetector(
                                    on_tap=sacuvaj_lozinku,
                                    content=ft.Container(
                                        width=110,
                                        height=38,
                                        border=ft.Border.all(1.5, "black"),
                                        border_radius=19,
                                        alignment=ft.Alignment(0, 0),
                                        content=ft.Text("Sačuvaj", size=13, weight=ft.FontWeight.BOLD, color="black"),
                                    )
                                )
                            ]
                        )
                    ]
                )
            )
        )
        page.show_dialog(dijalog)
    def otvori_prijavi_problem(e):
        tf_problem = ft.TextField(
            multiline=True,
            min_lines=8,
            max_lines=10,
            border=ft.InputBorder.NONE,
            text_style=ft.TextStyle(color="black", size=14),
            on_focus=lambda e: postavi_vidljivost_menija(False) if postavi_vidljivost_menija else None,
            on_blur=lambda e: postavi_vidljivost_menija(True) if postavi_vidljivost_menija else None,
        )

        def posalji_problem(ev):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            tekst = (tf_problem.value or "").strip()
            if tekst:
                sacuvaj_prijavu_problema(korisnik["id"], tekst)
                prikazi_glavno_podesavanje()

        def nazad_iz_problema(ev):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            prikazi_glavno_podesavanje()

        glavni_kontejner.content = ft.Column(
            spacing=14,
            controls=[
                ft.Row(
                    controls=[
                        ft.GestureDetector(
                            on_tap=nazad_iz_problema,
                            content=ft.Icon(ft.Icons.ARROW_BACK, color="black", size=26),
                        )
                    ]
                ),
                ft.Container(height=15),
                ft.Text("Prijavi problem:", size=22, weight=ft.FontWeight.BOLD, color="black"),
                ft.Container(
                    height=240,
                    border=ft.Border.all(2, "black"),
                    padding=10,
                    content=tf_problem,
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    controls=[
                        ft.GestureDetector(
                            on_tap=posalji_problem,
                            content=ft.Container(
                                width=150,
                                height=44,
                                bgcolor=TIRKIZNA,
                                border_radius=22,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Text("Prijavi", size=15, weight=ft.FontWeight.BOLD, color="black"),
                            )
                        )
                    ]
                )
            ]
        )
        page.update()

    def potvrdi_brisanje_profila(e):
        def izvrsi_brisanje(ev):
            obrisi_profil_u_bazi(korisnik["id"])
            stanje_aplikacije["korisnik"] = None
            page.pop_dialog()
            vrati_na_prijavu()

        dijalog_brisanje = ft.AlertDialog(
            title=ft.Text("Brisanje profila", weight=ft.FontWeight.BOLD),
            content=ft.Text("Da li ste sigurni da želite trajno da obrišete svoj profil?"),
            actions=[
                ft.TextButton("Odustani", on_click=lambda ev: page.pop_dialog()),
                ft.TextButton("Obriši", on_click=izvrsi_brisanje),
            ]
        )
        page.show_dialog(dijalog_brisanje)

    def prikazi_glavno_podesavanje():
        puno_ime_pocetno = f"{korisnik['ime']} {korisnik['prezime']}".strip()
        okvir_ime, tf_ime = napravi_zaobljeno_polje(puno_ime_pocetno, "Ime i prezime..")
        okvir_lokacija, tf_lokacija = napravi_zaobljeno_polje(korisnik.get("lokacija") or "", "Lokacija..")
        okvir_telefon, tf_telefon = napravi_zaobljeno_polje(korisnik.get("telefon") or "", "Telefon..")
        okvir_email, tf_email = napravi_zaobljeno_polje(korisnik["email"], "E-mail..")
        poruka_status = ft.Text("", color="red", size=12, weight=ft.FontWeight.BOLD)

        krug_slike = ft.Container(content=napravi_sliku_profila(izabrana_slika_b64, 110, 70))

        async def izaberi_profilnu_sliku(e):
            nonlocal izabrana_slika_b64
            fajlovi = await file_picker.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.IMAGE,
                with_data=True,
            )
            if fajlovi and len(fajlovi) > 0:
                f = fajlovi[0]
                if f.bytes:
                    izabrana_slika_b64 = bajtovi_u_base64(f.bytes)
                elif f.path:
                    izabrana_slika_b64 = fajl_u_base64(f.path)
                krug_slike.content = napravi_sliku_profila(izabrana_slika_b64, 110, 70)
                dugme_ukloni_sliku.visible = bool(izabrana_slika_b64)
                page.update()

        def ukloni_sliku_profila(ev):
            nonlocal izabrana_slika_b64
            izabrana_slika_b64 = None
            krug_slike.content = napravi_sliku_profila(None, 110, 70)
            dugme_ukloni_sliku.visible = False
            page.update()

        dugme_ukloni_sliku = ft.GestureDetector(
            visible=bool(izabrana_slika_b64),
            on_tap=ukloni_sliku_profila,
            content=ft.Text("Ukloni sliku", size=12, weight=ft.FontWeight.BOLD, color="red"),
        )
        def sacuvaj_izmene(e):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            delovi_imena = (tf_ime.value or "").strip().split(" ", 1)
            novo_ime = delovi_imena[0] if delovi_imena else ""
            novo_prezime = delovi_imena[1] if len(delovi_imena) > 1 else ""
            nova_lok = (tf_lokacija.value or "").strip()
            novi_tel = (tf_telefon.value or "").strip()
            novi_mail = (tf_email.value or "").strip()

            if not novo_ime or not novi_mail:
                poruka_status.value = "Ime i e-mail su obavezni."
                page.update()
                return

            uspeh, rezultat = azuriraj_profil(korisnik["id"], novo_ime, novo_prezime, nova_lok, novi_tel, novi_mail, izabrana_slika_b64)
            if uspeh:
                stanje_aplikacije["korisnik"] = rezultat
                vrati_na_profil()
            else:
                poruka_status.value = rezultat
                page.update()

        def izadji_iz_podesavanja(e):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            vrati_na_profil()

        polja_forme = [okvir_ime]
        if not je_admin:
            polja_forme.extend([okvir_lokacija, okvir_telefon])
        polja_forme.append(okvir_email)

        dugme_lozinka = ft.GestureDetector(
            on_tap=otvori_dijalog_lozinke,
            content=ft.Container(
                height=44,
                border=ft.Border.all(1.5, "black"),
                border_radius=22,
                alignment=ft.Alignment(0, 0),
                content=ft.Text("Promeni lozinku", size=14, weight=ft.FontWeight.BOLD, color="black"),
            )
        )
        polja_forme.append(dugme_lozinka)

        donja_dugmad = []
        if not je_admin:
            donja_dugmad.append(
                ft.GestureDetector(
                    on_tap=otvori_prijavi_problem,
                    content=ft.Container(
                        width=165,
                        height=42,
                        border=ft.Border.all(1.5, "black"),
                        border_radius=21,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text("Prijavi problem", size=14, weight=ft.FontWeight.BOLD, color="black"),
                    )
                )
            )

        donja_dugmad.append(
            ft.GestureDetector(
                on_tap=potvrdi_brisanje_profila,
                content=ft.Container(
                    width=165,
                    height=42,
                    border=ft.Border.all(1.5, "black"),
                    border_radius=21,
                    alignment=ft.Alignment(0, 0),
                    content=ft.Text("Obriši profil", size=14, weight=ft.FontWeight.BOLD, color="red"),
                )
            )
        )

        glavni_kontejner.content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.GestureDetector(
                            on_tap=izadji_iz_podesavanja,
                            content=ft.Icon(ft.Icons.CLOSE, color=TIRKIZNA, size=32),
                        ),
                        ft.Text("Podešavanje profila", size=22, weight=ft.FontWeight.BOLD, color="black"),
                        ft.GestureDetector(
                            on_tap=sacuvaj_izmene,
                            content=ft.Icon(ft.Icons.CHECK, color=TIRKIZNA, size=32),
                        ),
                    ]
                ),
                ft.GestureDetector(
                    on_tap=izaberi_profilnu_sliku,
                    content=ft.Stack(
                        width=115,
                        height=115,
                        controls=[
                            krug_slike,
                            ft.Container(
                                width=32,
                                height=32,
                                bgcolor=TIRKIZNA,
                                border_radius=16,
                                right=2,
                                bottom=2,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Icon(ft.Icons.ADD, color="white", size=22),
                            )
                        ]
                    ),
                ),
                dugme_ukloni_sliku,
                *polja_forme,
                poruka_status,
                ft.Container(height=4),
                *donja_dugmad,
                ft.Container(height=10),
            ]
        )
        page.update()

    prikazi_glavno_podesavanje()
    return glavni_kontejner
