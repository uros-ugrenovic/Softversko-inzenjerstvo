import flet as ft
from baza import dohvati_oglase, promeni_omiljeno_u_bazi
from slike_pomocnik import napravi_sliku_oglasa
from detalji_oglasa import prikazi_detalje_oglasa

def prikazi_omiljeno(page: ft.Page, stanje_aplikacije: dict, otvori_cet=None):
    KARTICA_PLAVA = "#5C67E6"
    TIRKIZNA = "#29C7C9"
    TAMNO_PLAVA = "#0D166B"

    korisnik = stanje_aplikacije["korisnik"]
    if not korisnik:
        return ft.Container(
            expand=True,
            alignment=ft.Alignment(0, 0),
            content=ft.Text(
                "Prijavite se da biste videli sačuvane oglase.",
                size=16,
                weight=ft.FontWeight.BOLD,
                color="#555555",
            ),
        )

    korisnik_id = korisnik["id"]

    glavni_kontejner = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=15, right=15, top=15, bottom=5),
    )

    lista_kartica = ft.Column(
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    def ukloni_iz_omiljenih(oglas):
        promeni_omiljeno_u_bazi(oglas["id"], korisnik_id)
        vrati_na_omiljeno()

    def otvori_oglas(oglas_id):
        glavni_kontejner.padding = 0
        glavni_kontejner.content = prikazi_detalje_oglasa(
            page,
            oglas_id,
            stanje_aplikacije,
            vrati_na_omiljeno,
            otvori_cet,
        )
        page.update()

    def napravi_karticu(oglas):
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
                                on_tap=lambda e, o=oglas: ukloni_iz_omiljenih(o),
                                content=ft.Icon(
                                    ft.Icons.FAVORITE,
                                    color=TAMNO_PLAVA,
                                    size=26,
                                ),
                            ),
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

    def vrati_na_omiljeno():
        glavni_kontejner.padding = ft.Padding.only(left=15, right=15, top=15, bottom=5)
        lista_kartica.controls.clear()
        svi_oglasi = dohvati_oglase(korisnik_id)
        sacuvani = [o for o in svi_oglasi if o["omiljeno"]]

        if not sacuvani:
            lista_kartica.controls.append(
                ft.Container(
                    padding=ft.Padding.only(top=150),
                    alignment=ft.Alignment(0, 0),
                    content=ft.Text(
                        "Nemate sačuvanih oglasa.",
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        color="#555555",
                    ),
                )
            )
        else:
            for oglas in sacuvani:
                lista_kartica.controls.append(napravi_karticu(oglas))

        glavni_kontejner.content = lista_kartica
        if page:
            page.update()

    vrati_na_omiljeno()
    return glavni_kontejner
