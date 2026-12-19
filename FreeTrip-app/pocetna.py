import flet as ft
from baza import dohvati_oglase, promeni_omiljeno_u_bazi
from slike_pomocnik import napravi_sliku_oglasa
from detalji_oglasa import prikazi_detalje_oglasa

def prikazi_pocetnu(page: ft.Page, kategorija: str, stanje_aplikacije: dict, otvori_cet=None):
    KARTICA_PLAVA = "#5C67E6"
    TIRKIZNA = "#29C7C9"
    TAMNO_PLAVA = "#0D166B"

    korisnik = stanje_aplikacije["korisnik"]
    korisnik_id = korisnik["id"] if korisnik else None

    glavni_kontejner = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=15, right=15, top=0, bottom=0),
    )

    lista_kartica = ft.Column(
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    def promeni_omiljeno(oglas, ikona_srca):
        if not korisnik_id or korisnik_id == oglas["korisnik_id"]:
            return
        novi_status = promeni_omiljeno_u_bazi(oglas["id"], korisnik_id)
        oglas["omiljeno"] = novi_status
        ikona_srca.color = TAMNO_PLAVA if novi_status else TIRKIZNA
        ikona_srca.update()

    def otvori_oglas(oglas_id):
        glavni_kontejner.padding = 0
        glavni_kontejner.content = prikazi_detalje_oglasa(
            page,
            oglas_id,
            stanje_aplikacije,
            vrati_na_listu,
            otvori_cet,
        )
        page.update()

    def napravi_karticu(oglas):
        ikona_srca = ft.Icon(
            ft.Icons.FAVORITE,
            color=TAMNO_PLAVA if oglas["omiljeno"] else TIRKIZNA,
            size=26,
        )

        if oglas["tip"] == "putovanje":
            detalji_lokacije = [
                ft.Text(f"Telefon: {oglas['telefon']}", size=11, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text("Ruta:", size=11, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Od: {oglas['od_mesto']}", size=11, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Do: {oglas['do_mesto']}", size=11, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Postavljeno: {oglas['datum_postavljanja']}", size=11, weight=ft.FontWeight.BOLD, color="black"),
            ]
        else:
            grad = (oglas.get("adresa") or "").split(",")[-1].strip()
            detalji_lokacije = [
                ft.Text(f"Telefon: {oglas['telefon']}", size=11, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Lokacija: {grad}", size=11, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Postavljeno: {oglas['datum_postavljanja']}", size=11, weight=ft.FontWeight.BOLD, color="black"),
            ]

        return ft.Container(
            bgcolor=KARTICA_PLAVA,
            border_radius=25,
            padding=14,
            height=138,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.GestureDetector(
                        on_tap=lambda e, oid=oglas["id"]: otvori_oglas(oid),
                        content=napravi_sliku_oglasa(oglas.get("slika"), 95, 95, 15),
                    ),
                    ft.GestureDetector(
                        expand=True,
                        on_tap=lambda e, oid=oglas["id"]: otvori_oglas(oid),
                        content=ft.Column(
                            spacing=1,
                            alignment=ft.MainAxisAlignment.CENTER,
                            controls=[
                                ft.Text(
                                    oglas["naslov"],
                                    size=15,
                                    weight=ft.FontWeight.BOLD,
                                    color="black",
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                                *detalji_lokacije,
                            ],
                        ),
                    ),
                    ft.Column(
                        height=110,
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        horizontal_alignment=ft.CrossAxisAlignment.END,
                        controls=[
                            ft.GestureDetector(
                                on_tap=lambda e, o=oglas, s=ikona_srca: promeni_omiljeno(o, s),
                                content=ikona_srca,
                            ) if (korisnik_id != oglas["korisnik_id"]) else ft.Container(width=26, height=26),
                            ft.GestureDetector(
                                on_tap=lambda e, oid=oglas["id"]: otvori_oglas(oid),
                                content=ft.Text(
                                    oglas["autor"],
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color="black",
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def osvezi_listu(tekst_pretrage=""):
        svi_oglasi = dohvati_oglase(korisnik_id)
        lista_kartica.controls.clear()
        lista_kartica.controls.append(ft.Container(height=58))
        pojam = tekst_pretrage.lower().strip()

        for oglas in svi_oglasi:
            if kategorija != "sve" and oglas["tip"] != kategorija:
                continue
            adresa_tekst = (oglas.get("adresa") or "").lower()
            od_tekst = (oglas.get("od_mesto") or "").lower()
            do_tekst = (oglas.get("do_mesto") or "").lower()
            if pojam and pojam not in oglas["naslov"].lower() and pojam not in adresa_tekst and pojam not in od_tekst and pojam not in do_tekst:
                continue
            lista_kartica.controls.append(napravi_karticu(oglas))

        lista_kartica.controls.append(ft.Container(height=25))

        if page:
            page.update()

    polje_pretrage = ft.Container(
        top=12,
        left=0,
        right=0,
        bgcolor=TIRKIZNA,
        border_radius=25,
        height=44,
        padding=ft.Padding.symmetric(horizontal=16),
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=8,
            color="#40000000",
            offset=ft.Offset(0, 3),
        ),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.TextField(
                    hint_text="Pretraga...",
                    hint_style=ft.TextStyle(color="#1C8C8E", size=14, weight=ft.FontWeight.BOLD),
                    text_style=ft.TextStyle(color="black", size=14, weight=ft.FontWeight.BOLD),
                    border=ft.InputBorder.NONE,
                    expand=True,
                    on_change=lambda e: osvezi_listu(e.control.value),
                ),
                ft.Icon(ft.Icons.SEARCH, color="black", size=24),
            ],
        ),
    )

    def vrati_na_listu():
        glavni_kontejner.padding = ft.Padding.only(left=15, right=15, top=0, bottom=0)
        glavni_kontejner.content = ft.Stack(
            expand=True,
            controls=[
                lista_kartica,
                polje_pretrage,
            ],
        )
        osvezi_listu()

    vrati_na_listu()
    return glavni_kontejner
