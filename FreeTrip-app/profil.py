import flet as ft
from baza import prijavi_korisnika, registruj_korisnika, dohvati_moje_oglase
from podesavanje_profila import prikazi_podesavanje_profila
from forma_oglasa import prikazi_formu_oglasa
from slike_pomocnik import napravi_sliku_oglasa, napravi_sliku_profila

def prikazi_profil(page: ft.Page, stanje_aplikacije: dict, postavi_vidljivost_menija=None):
    PLAVA_GLAVNA = "#3E46D6"
    KARTICA_PLAVA = "#5C67E6"
    TIRKIZNA = "#29C7C9"

    glavni_kontejner = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=20, right=20, top=15, bottom=5),
    )

    def napravi_unos(labela, je_lozinka=False):
        return ft.Column(
            spacing=4,
            controls=[
                ft.Text(labela, size=14, weight=ft.FontWeight.BOLD, color="black"),
                ft.Container(
                    height=44,
                    border=ft.Border.all(1.5, "black"),
                    border_radius=22,
                    padding=ft.Padding.symmetric(horizontal=15),
                    alignment=ft.Alignment(0, 0),
                    content=ft.TextField(
                        password=je_lozinka,
                        can_reveal_password=je_lozinka,
                        border=ft.InputBorder.NONE,
                        text_style=ft.TextStyle(color="black", size=14),
                        on_focus=lambda e: postavi_vidljivost_menija(False) if postavi_vidljivost_menija else None,
                        on_blur=lambda e: postavi_vidljivost_menija(True) if postavi_vidljivost_menija else None,
                    )
                )
            ]
        )

    def prikazi_ekran_prijave():
        poruka_greske = ft.Text("", color="red", size=13, weight=ft.FontWeight.BOLD)
        polje_email = napravi_unos("E-mail:")
        polje_lozinka = napravi_unos("Lozinka:", je_lozinka=True)

        def klik_prijava(e):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            email_val = polje_email.controls[1].content.value.strip()
            lozinka_val = polje_lozinka.controls[1].content.value.strip()

            if not email_val or not lozinka_val:
                poruka_greske.value = "Unesite e-mail i lozinku."
                page.update()
                return

            korisnik = prijavi_korisnika(email_val, lozinka_val)
            if korisnik:
                stanje_aplikacije["korisnik"] = korisnik
                prikazi_moj_profil()
            else:
                poruka_greske.value = "Pogrešan e-mail ili lozinka."
                page.update()

        glavni_kontejner.content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=16,
            controls=[
                ft.Container(height=15),
                ft.Text("Prijavi se", size=30, weight=ft.FontWeight.BOLD, color="black"),
                ft.Container(height=20),
                polje_email,
                polje_lozinka,
                ft.Row(
                    alignment=ft.MainAxisAlignment.START,
                    controls=[
                        ft.Text("Nemate nalog? ", size=13, weight=ft.FontWeight.BOLD, color="black"),
                        ft.GestureDetector(
                            on_tap=lambda e: prikazi_ekran_registracije(),
                            content=ft.Text("Napravi nalog.", size=13, weight=ft.FontWeight.BOLD, color=PLAVA_GLAVNA),
                        ),
                    ]
                ),
                poruka_greske,
                ft.Container(height=10),
                ft.GestureDetector(
                    on_tap=klik_prijava,
                    content=ft.Container(
                        width=160,
                        height=46,
                        border=ft.Border.all(1.5, "black"),
                        border_radius=23,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text("Prijavi se", size=15, weight=ft.FontWeight.BOLD, color="black"),
                    )
                ),
            ]
        )
        page.update()

    def prikazi_ekran_registracije():
        poruka_greske = ft.Text("", color="red", size=13, weight=ft.FontWeight.BOLD)
        polje_ime = napravi_unos("Ime:")
        polje_prezime = napravi_unos("Prezime:")
        polje_telefon = napravi_unos("Telefon:")
        polje_email = napravi_unos("E-mail:")
        polje_lozinka1 = napravi_unos("Lozinka:", je_lozinka=True)
        polje_lozinka2 = napravi_unos("Lozinka:", je_lozinka=True)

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
            ],
        )
        indikator_jacine = ft.Column(
            spacing=4,
            controls=[
                linija_jacine,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Slaba", size=11, weight=ft.FontWeight.BOLD, color="black"),
                        ft.Text("Jaka", size=11, weight=ft.FontWeight.BOLD, color="black"),
                        ft.Text("Veoma jaka", size=11, weight=ft.FontWeight.BOLD, color="black"),
                    ],
                ),
            ],
        )

        def proveri_jacinu(e):
            loz = polje_lozinka1.controls[1].content.value or ""
            if len(loz) == 0:
                tacka_jacine.left = 0
            elif len(loz) < 5:
                tacka_jacine.left = 50
            elif len(loz) < 8:
                tacka_jacine.left = 165
            else:
                tacka_jacine.left = 300
            linija_jacine.update()

        polje_lozinka1.controls[1].content.on_change = proveri_jacinu

        def klik_registracija(e):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            ime_v = polje_ime.controls[1].content.value.strip()
            prezime_v = polje_prezime.controls[1].content.value.strip()
            telefon_v = polje_telefon.controls[1].content.value.strip()
            email_v = polje_email.controls[1].content.value.strip()
            loz1_v = polje_lozinka1.controls[1].content.value.strip()
            loz2_v = polje_lozinka2.controls[1].content.value.strip()

            if not ime_v or not prezime_v or not email_v or not loz1_v:
                poruka_greske.value = "Popunite sva obavezna polja."
                page.update()
                return

            if loz1_v != loz2_v:
                poruka_greske.value = "Lozinke se ne poklapaju."
                page.update()
                return

            uspeh, rezultat = registruj_korisnika(ime_v, prezime_v, telefon_v, email_v, loz1_v)
            if uspeh:
                stanje_aplikacije["korisnik"] = rezultat
                prikazi_moj_profil()
            else:
                poruka_greske.value = rezultat
                page.update()

        glavni_kontejner.content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=[
                ft.Text("Registruj se", size=28, weight=ft.FontWeight.BOLD, color="black"),
                polje_ime,
                polje_prezime,
                polje_telefon,
                polje_email,
                polje_lozinka1,
                indikator_jacine,
                polje_lozinka2,
                ft.Row(
                    alignment=ft.MainAxisAlignment.START,
                    controls=[
                        ft.Text("Već imate nalog? ", size=13, weight=ft.FontWeight.BOLD, color="black"),
                        ft.GestureDetector(
                            on_tap=lambda e: prikazi_ekran_prijave(),
                            content=ft.Text("Prijavi se.", size=13, weight=ft.FontWeight.BOLD, color=PLAVA_GLAVNA),
                        ),
                    ]
                ),
                poruka_greske,
                ft.GestureDetector(
                    on_tap=klik_registracija,
                    content=ft.Container(
                        width=160,
                        height=44,
                        border=ft.Border.all(1.5, "black"),
                        border_radius=22,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text("Registruj se", size=15, weight=ft.FontWeight.BOLD, color="black"),
                    )
                ),
                ft.Container(height=10),
            ]
        )
        page.update()

    def prikazi_moj_profil():
        if postavi_vidljivost_menija:
            postavi_vidljivost_menija(True)
        korisnik = stanje_aplikacije["korisnik"]
        je_admin = (korisnik.get("uloga") == "admin")

        def odjavi_se(e):
            stanje_aplikacije["korisnik"] = None
            prikazi_ekran_prijave()

        def otvori_podesavanje(e):
            glavni_kontejner.content = prikazi_podesavanje_profila(page, stanje_aplikacije, prikazi_moj_profil, prikazi_ekran_prijave, postavi_vidljivost_menija)
            glavni_kontejner.update()

        def otvori_formu_oglasa(izabrani_oglas=None):
            glavni_kontejner.content = prikazi_formu_oglasa(page, stanje_aplikacije, prikazi_moj_profil, izabrani_oglas, postavi_vidljivost_menija)
            glavni_kontejner.update()

        zaglavlje_profila = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(
                    "Admin profil" if je_admin else "Moj profil",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color="black"
                ),
                ft.GestureDetector(
                    on_tap=odjavi_se,
                    content=ft.Text("Odjavi se", size=13, weight=ft.FontWeight.BOLD, color="red")
                )
            ]
        )

        info_kolona = [
            ft.Text(f"{korisnik['ime']} {korisnik['prezime']}", size=20, weight=ft.FontWeight.BOLD, color="black"),
        ]
        if not je_admin:
            info_kolona.extend([
                ft.Text(f"Lokacija: {korisnik.get('lokacija') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Telefon: {korisnik.get('telefon') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Mail: {korisnik['email']}", size=12, weight=ft.FontWeight.BOLD, color="black"),
            ])

        korisnik_kartica = ft.Row(
            spacing=16,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                napravi_sliku_profila(korisnik.get("slika"), 95, 60),
                ft.Column(
                    expand=True,
                    spacing=3,
                    controls=info_kolona
                )
            ]
        )

        dugme_podesavanja = ft.GestureDetector(
            on_tap=otvori_podesavanje,
            content=ft.Container(
                height=38,
                bgcolor=PLAVA_GLAVNA,
                border_radius=19,
                alignment=ft.Alignment(0, 0),
                content=ft.Text("Podešavanje profila", color="white", size=13, weight=ft.FontWeight.BOLD),
            )
        )

        elementi_ekrana = [
            zaglavlje_profila,
            korisnik_kartica,
            dugme_podesavanja,
        ]

        if not je_admin:
            moji_oglasi = dohvati_moje_oglase(korisnik["id"])
            kartice_mojih_oglasa = []

            for oglas in moji_oglasi:
                kartice_mojih_oglasa.append(
                    ft.Container(
                        bgcolor=KARTICA_PLAVA,
                        border_radius=25,
                        padding=14,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                napravi_sliku_oglasa(oglas.get("slika"), 90, 90, 15),
                                ft.Column(
                                    expand=True,
                                    spacing=4,
                                    controls=[
                                        ft.Text(oglas["naslov"], size=15, weight=ft.FontWeight.BOLD, color="black"),
                                        ft.Text(oglas["datum_postavljanja"], size=11, weight=ft.FontWeight.BOLD, color="black"),
                                    ],
                                ),
                                ft.Column(
                                    height=90,
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    horizontal_alignment=ft.CrossAxisAlignment.END,
                                    controls=[
                                        ft.Stack(
                                            width=32,
                                            height=32,
                                            alignment=ft.Alignment(0, 0),
                                            controls=[
                                                ft.Icon(ft.Icons.FAVORITE, color=TIRKIZNA, size=32),
                                                ft.Text(str(oglas["broj_lajkova"]), size=10, weight=ft.FontWeight.BOLD, color="black"),
                                            ],
                                        ),
                                        ft.GestureDetector(
                                            on_tap=lambda e, o=oglas: otvori_formu_oglasa(o),
                                            content=ft.Container(
                                                width=85,
                                                height=30,
                                                bgcolor=TIRKIZNA,
                                                border_radius=15,
                                                alignment=ft.Alignment(0, 0),
                                                content=ft.Text("Izmeni", size=12, weight=ft.FontWeight.BOLD, color="black"),
                                            ),
                                        ),
                                    ],
                                ),
                            ],
                        ),
                    )
                )

            elementi_ekrana.extend([
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Moji oglasi", size=22, weight=ft.FontWeight.BOLD, color="black"),
                        ft.GestureDetector(
                            on_tap=lambda e: otvori_formu_oglasa(None),
                            content=ft.Container(
                                width=30,
                                height=30,
                                bgcolor=TIRKIZNA,
                                border_radius=15,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Icon(ft.Icons.ADD, color="white", size=22),
                            ),
                        ),
                    ],
                ),
                *kartice_mojih_oglasa,
            ])

        glavni_kontejner.content = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=14,
            controls=elementi_ekrana,
        )
        page.update()

    if stanje_aplikacije["korisnik"] is None:
        prikazi_ekran_prijave()
    else:
        prikazi_moj_profil()

    return glavni_kontejner
