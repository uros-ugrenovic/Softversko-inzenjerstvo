import flet as ft
from baza import dohvati_korisnika_po_id, dohvati_moje_oglase, promeni_omiljeno_u_bazi, azuriraj_profil, obrisi_profil_u_bazi, admin_resetuj_lozinku
from slike_pomocnik import napravi_sliku_profila, napravi_sliku_oglasa, fajl_u_base64, bajtovi_u_base64
from forma_oglasa import prikazi_formu_oglasa

def prikazi_javni_profil(page: ft.Page, cilj_korisnik_id: int, stanje_aplikacije: dict, vrati_nazad, otvori_oglas_fn=None, admin_mod=False):
    PLAVA_GLAVNA = "#3E46D6"
    KARTICA_PLAVA = "#5C67E6"
    TIRKIZNA = "#29C7C9"
    TAMNO_PLAVA = "#0D166B"

    trenutni_korisnik = stanje_aplikacije.get("korisnik")
    moj_id = trenutni_korisnik["id"] if trenutni_korisnik else None
    je_admin = bool(trenutni_korisnik and trenutni_korisnik.get("uloga") == "admin")

    glavni_kontejner = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=20, right=20, top=12, bottom=5),
    )

    def otvori_podesavanje_za_korisnika(cilj_korisnik):
        izabrana_slika_b64 = [cilj_korisnik.get("slika")]
        file_picker = ft.FilePicker()

        def napravi_polje(pocetni, hint, je_loz=False):
            tf = ft.TextField(
                value=pocetni,
                hint_text=hint,
                hint_style=ft.TextStyle(color="#888888", size=14, weight=ft.FontWeight.BOLD),
                text_style=ft.TextStyle(color="black", size=14, weight=ft.FontWeight.BOLD),
                border=ft.InputBorder.NONE,
                password=je_loz,
                can_reveal_password=je_loz,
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

        puno_ime = f"{cilj_korisnik['ime']} {cilj_korisnik['prezime']}".strip()
        okvir_ime, tf_ime = napravi_polje(puno_ime, "Ime i prezime..")
        okvir_lok, tf_lok = napravi_polje(cilj_korisnik.get("lokacija") or "", "Lokacija..")
        okvir_tel, tf_tel = napravi_polje(cilj_korisnik.get("telefon") or "", "Telefon..")
        okvir_mail, tf_mail = napravi_polje(cilj_korisnik["email"], "E-mail..")
        poruka = ft.Text("", color="red", size=12, weight=ft.FontWeight.BOLD)
        krug_slike = ft.Container(content=napravi_sliku_profila(izabrana_slika_b64[0], 110, 70))

        async def izaberi_sliku(e):
            fajlovi = await file_picker.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.IMAGE,
                with_data=True,
            )
            if fajlovi:
                f = fajlovi[0]
                if f.bytes:
                    izabrana_slika_b64[0] = bajtovi_u_base64(f.bytes)
                elif f.path:
                    izabrana_slika_b64[0] = fajl_u_base64(f.path)
                krug_slike.content = napravi_sliku_profila(izabrana_slika_b64[0], 110, 70)
                page.update()

        def sacuvaj(e):
            delovi = (tf_ime.value or "").strip().split(" ", 1)
            n_ime = delovi[0] if delovi else ""
            n_prez = delovi[1] if len(delovi) > 1 else ""
            if not n_ime or not (tf_mail.value or "").strip():
                poruka.value = "Ime i e-mail su obavezni."
                page.update()
                return
            uspeh, rez = azuriraj_profil(
                cilj_korisnik["id"],
                n_ime,
                n_prez,
                (tf_lok.value or "").strip(),
                (tf_tel.value or "").strip(),
                (tf_mail.value or "").strip(),
                izabrana_slika_b64[0],
            )
            if uspeh:
                osvezi()
            else:
                poruka.value = rez
                page.update()
        def otvori_reset_lozinke(e):
            poruka_l = ft.Text("", size=12, weight=ft.FontWeight.BOLD, color="red")
            okvir_n, tf_n = napravi_polje("", "Nova lozinka..", True)
            okvir_p, tf_p = napravi_polje("", "Ponovljena lozinka..", True)

            def sacuvaj_novu(ev):
                if not tf_n.value or not tf_p.value:
                    poruka_l.value = "Popunite oba polja."
                    page.update()
                    return
                if tf_n.value != tf_p.value:
                    poruka_l.value = "Lozinke se ne poklapaju."
                    page.update()
                    return
                admin_resetuj_lozinku(cilj_korisnik["id"], tf_n.value)
                page.pop_dialog()

            dijalog_l = ft.AlertDialog(
                bgcolor="#F0F0F0",
                content=ft.Container(
                    width=290,
                    content=ft.Column(
                        tight=True,
                        spacing=10,
                        controls=[
                            ft.Text("Nova lozinka", size=13, weight=ft.FontWeight.BOLD, color="black"),
                            okvir_n,
                            ft.Text("Ponovljena lozinka", size=13, weight=ft.FontWeight.BOLD, color="black"),
                            okvir_p,
                            poruka_l,
                            ft.Row(
                                alignment=ft.MainAxisAlignment.END,
                                controls=[
                                    ft.GestureDetector(
                                        on_tap=sacuvaj_novu,
                                        content=ft.Container(
                                            width=110,
                                            height=38,
                                            border=ft.Border.all(1.5, "black"),
                                            border_radius=19,
                                            alignment=ft.Alignment(0, 0),
                                            content=ft.Text("Sačuvaj", size=13, weight=ft.FontWeight.BOLD, color="black"),
                                        ),
                                    )
                                ],
                            ),
                        ],
                    ),
                ),
            )
            page.show_dialog(dijalog_l)

        def potvrdi_brisanje(e):
            def izvrsi(ev):
                obrisi_profil_u_bazi(cilj_korisnik["id"])
                page.pop_dialog()
                vrati_nazad()

            dijalog = ft.AlertDialog(
                title=ft.Text("Brisanje profila", weight=ft.FontWeight.BOLD),
                content=ft.Text("Da li ste sigurni da želite trajno da obrišete ovaj nalog?"),
                actions=[
                    ft.TextButton("Odustani", on_click=lambda ev: page.pop_dialog()),
                    ft.TextButton("Obriši", on_click=izvrsi),
                ],
            )
            page.show_dialog(dijalog)

        glavni_kontejner.content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.GestureDetector(
                            on_tap=lambda e: osvezi(),
                            content=ft.Icon(ft.Icons.CLOSE, color=TIRKIZNA, size=32),
                        ),
                        ft.Text("Podešavanje profila", size=22, weight=ft.FontWeight.BOLD, color="black"),
                        ft.GestureDetector(
                            on_tap=sacuvaj,
                            content=ft.Icon(ft.Icons.CHECK, color=TIRKIZNA, size=32),
                        ),
                    ],
                ),
                ft.GestureDetector(
                    on_tap=izaberi_sliku,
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
                            ),
                        ],
                    ),
                ),
                okvir_ime,
                okvir_lok,
                okvir_tel,
                okvir_mail,
                ft.GestureDetector(
                    on_tap=otvori_reset_lozinke,
                    content=ft.Container(
                        height=44,
                        border=ft.Border.all(1.5, "black"),
                        border_radius=22,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text("Promeni lozinku", size=14, weight=ft.FontWeight.BOLD, color="black"),
                    ),
                ),
                poruka,
                ft.GestureDetector(
                    on_tap=potvrdi_brisanje,
                    content=ft.Container(
                        width=165,
                        height=42,
                        border=ft.Border.all(1.5, "black"),
                        border_radius=21,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text("Obriši profil", size=14, weight=ft.FontWeight.BOLD, color="red"),
                    ),
                ),
            ],
        )
        page.update()
    def osvezi():
        cilj = dohvati_korisnika_po_id(cilj_korisnik_id)
        if not cilj:
            vrati_nazad()
            return

        oglasi_korisnika = dohvati_moje_oglase(cilj_korisnik_id)
        puno_ime = f"{cilj['ime']} {cilj['prezime']}".strip()
        elementi = [
            ft.Row(
                spacing=12,
                controls=[
                    ft.GestureDetector(
                        on_tap=lambda e: vrati_nazad(),
                        content=ft.Icon(ft.Icons.ARROW_BACK, color="black", size=26),
                    ),
                    ft.Text(
                        "Profil korisnika" if (je_admin and admin_mod) else "Svi oglasi korisnika",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color="black",
                    ),
                ],
            ),
        ]

        if je_admin and admin_mod:
            elementi.extend([
                ft.Row(
                    spacing=16,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        napravi_sliku_profila(cilj.get("slika"), 95, 60),
                        ft.Column(
                            expand=True,
                            spacing=3,
                            controls=[
                                ft.Text(puno_ime, size=20, weight=ft.FontWeight.BOLD, color="black"),
                                ft.Text(f"Lokacija: {cilj.get('lokacija') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
                                ft.Text(f"Telefon: {cilj.get('telefon') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
                                ft.Text(f"Mail: {cilj['email']}", size=12, weight=ft.FontWeight.BOLD, color="black"),
                            ],
                        ),
                    ],
                ),
                ft.GestureDetector(
                    on_tap=lambda e: otvori_podesavanje_za_korisnika(cilj),
                    content=ft.Container(
                        height=38,
                        bgcolor=PLAVA_GLAVNA,
                        border_radius=19,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text("Podešavanje profila", color="white", size=13, weight=ft.FontWeight.BOLD),
                    ),
                ),
                ft.Text("Oglasi korisnika", size=18, weight=ft.FontWeight.BOLD, color="black"),
            ])
        else:
            elementi.append(
                ft.Row(
                    spacing=12,
                    controls=[
                        napravi_sliku_profila(cilj.get("slika"), 52, 30),
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text(puno_ime, size=18, weight=ft.FontWeight.BOLD, color="black"),
                                ft.Text(f"Ukupno oglasa: {len(oglasi_korisnika)}", size=12, weight=ft.FontWeight.BOLD, color="#555555"),
                            ],
                        ),
                    ],
                )
            )

        if not oglasi_korisnika:
            elementi.append(
                ft.Container(
                    padding=ft.Padding.only(top=40),
                    alignment=ft.Alignment(0, 0),
                    content=ft.Text("Korisnik nema aktivnih oglasa.", size=15, weight=ft.FontWeight.BOLD, color="#555555"),
                )
            )
        else:
            for o in oglasi_korisnika:
                if je_admin and admin_mod:
                    desni_deo = ft.GestureDetector(
                        on_tap=lambda e, og=o: setattr(
                            glavni_kontejner,
                            "content",
                            prikazi_formu_oglasa(page, stanje_aplikacije, osvezi, og),
                        ) or glavni_kontejner.update(),
                        content=ft.Container(
                            width=85,
                            height=30,
                            bgcolor=TIRKIZNA,
                            border_radius=15,
                            alignment=ft.Alignment(0, 0),
                            content=ft.Text("Izmeni", size=12, weight=ft.FontWeight.BOLD, color="black"),
                        ),
                    )
                else:
                    desni_deo = ft.Icon(ft.Icons.CHEVRON_RIGHT, color="white", size=26)

                elementi.append(
                    ft.GestureDetector(
                        on_tap=lambda e, oid=o["id"]: otvori_oglas_fn(oid) if otvori_oglas_fn else None,
                        content=ft.Container(
                            bgcolor=KARTICA_PLAVA,
                            border_radius=25,
                            padding=14,
                            content=ft.Row(
                                spacing=12,
                                controls=[
                                    napravi_sliku_oglasa(o.get("slika"), 85, 85, 15),
                                    ft.Column(
                                        expand=True,
                                        spacing=4,
                                        controls=[
                                            ft.Text(o["naslov"], size=15, weight=ft.FontWeight.BOLD, color="black", max_lines=2),
                                            ft.Text(o["datum_postavljanja"], size=11, weight=ft.FontWeight.BOLD, color="black"),
                                        ],
                                    ),
                                    desni_deo,
                                ],
                            ),
                        ),
                    )
                )

        elementi.append(ft.Container(height=10))
        glavni_kontejner.content = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            controls=elementi,
        )
        page.update()

    osvezi()
    return glavni_kontejner
