import flet as ft
from datetime import datetime
from baza import dodaj_oglas, izmeni_oglas, obrisi_oglas
from slike_pomocnik import fajl_u_base64, bajtovi_u_base64, napravi_sliku_oglasa, razdvoji_slike, spoji_slike

def prikazi_formu_oglasa(page: ft.Page, stanje_aplikacije: dict, vrati_nazad, oglas=None, postavi_vidljivost_menija=None):
    TIRKIZNA = "#29C7C9"
    korisnik = stanje_aplikacije["korisnik"]
    je_izmena = (oglas is not None)
    izabrani_tip = oglas["tip"] if je_izmena else "putovanje"
    lista_slika_b64 = razdvoji_slike(oglas.get("slika")) if je_izmena else []

    file_picker = ft.FilePicker()

    kontejner_glavne_slike = ft.Container()
    traka_malih_slika = ft.Row(spacing=8, scroll=ft.ScrollMode.AUTO)

    def ukloni_sliku(indeks):
        if 0 <= indeks < len(lista_slika_b64):
            lista_slika_b64.pop(indeks)
            osvezi_prikaz_slika()
            page.update()

    def osvezi_prikaz_slika():
        kontejner_glavne_slike.content = napravi_sliku_oglasa(
            spoji_slike(lista_slika_b64),
            sirina=125,
            visina=125,
            radijus=20,
            dodatak=ft.Icon(ft.Icons.ADD_CIRCLE, color="white", size=28),
        )
        traka_malih_slika.controls.clear()
        for idx, b64 in enumerate(lista_slika_b64):
            traka_malih_slika.controls.append(
                ft.Stack(
                    width=58,
                    height=58,
                    controls=[
                        napravi_sliku_oglasa(b64, sirina=54, visina=54, radijus=10),
                        ft.Container(
                            right=0,
                            top=0,
                            content=ft.GestureDetector(
                                on_tap=lambda e, i=idx: ukloni_sliku(i),
                                content=ft.Container(
                                    width=18,
                                    height=18,
                                    bgcolor="red",
                                    border_radius=9,
                                    alignment=ft.Alignment(0, 0),
                                    content=ft.Icon(ft.Icons.CLOSE, color="white", size=12),
                                ),
                            ),
                        ),
                    ],
                )
            )
        traka_malih_slika.visible = (len(lista_slika_b64) > 0)

    osvezi_prikaz_slika()

    async def izaberi_slike_oglasa(e):
        fajlovi = await file_picker.pick_files(
            allow_multiple=True,
            file_type=ft.FilePickerFileType.IMAGE,
            with_data=True,
        )
        if fajlovi:
            for f in fajlovi:
                if f.bytes:
                    lista_slika_b64.append(bajtovi_u_base64(f.bytes))
                elif f.path:
                    lista_slika_b64.append(fajl_u_base64(f.path))
            osvezi_prikaz_slika()
            page.update()

    def napravi_polje(pocetna_vrednost, hint, visina=42, viselinijsko=False):
        tf = ft.TextField(
            value=pocetna_vrednost or "",
            hint_text=hint,
            hint_style=ft.TextStyle(color="#888888", size=13, weight=ft.FontWeight.BOLD),
            text_style=ft.TextStyle(color="black", size=13, weight=ft.FontWeight.BOLD),
            border=ft.InputBorder.NONE,
            multiline=viselinijsko,
            min_lines=3 if viselinijsko else 1,
            max_lines=4 if viselinijsko else 1,
            on_focus=lambda e: postavi_vidljivost_menija(False) if postavi_vidljivost_menija else None,
            on_blur=lambda e: postavi_vidljivost_menija(True) if postavi_vidljivost_menija else None,
        )
        okvir = ft.Container(
            height=visina,
            border=ft.Border.all(1.5, "black"),
            border_radius=18 if viselinijsko else 21,
            padding=ft.Padding.symmetric(horizontal=15, vertical=4 if viselinijsko else 0),
            alignment=ft.Alignment(0, -1 if viselinijsko else 0),
            content=tf,
        )
        return okvir, tf
    okvir_naslov, tf_naslov = napravi_polje(oglas["naslov"] if je_izmena else "", "Naslov oglasa..")
    okvir_adresa, tf_adresa = napravi_polje(oglas.get("adresa") if je_izmena else "", "Adresa..")
    okvir_od, tf_od = napravi_polje(oglas.get("od_mesto") if je_izmena else "", "Od..")
    okvir_do, tf_do = napravi_polje(oglas.get("do_mesto") if je_izmena else "", "Do..")
    okvir_vreme, tf_vreme = napravi_polje(oglas.get("vreme_polaska") if je_izmena else "", "Datum i vreme polaska..")
    okvir_auto, tf_auto = napravi_polje(oglas.get("marka_auta") if je_izmena else "", "Marka automobila..")
    okvir_telefon, tf_telefon = napravi_polje(oglas.get("telefon") if je_izmena else "", "Broj telefona..")
    okvir_email, tf_email = napravi_polje(oglas.get("email") if je_izmena else "", "E-mail..")
    okvir_opis, tf_opis = napravi_polje(oglas.get("opis") if je_izmena else "", "Opis...", visina=85, viselinijsko=True)
    poruka_greske = ft.Text("", color="red", size=12, weight=ft.FontWeight.BOLD)

    def promeni_koristi_broj(e):
        if e.control.value:
            tf_telefon.value = korisnik.get("telefon") or ""
            tf_telefon.read_only = True
        else:
            tf_telefon.read_only = False
        page.update()

    def promeni_koristi_mail(e):
        if e.control.value:
            tf_email.value = korisnik.get("email") or ""
            tf_email.read_only = True
        else:
            tf_email.read_only = False
        page.update()

    cb_broj = ft.Checkbox(
        label="Koristi postojeći broj",
        label_style=ft.TextStyle(color="black", size=12, weight=ft.FontWeight.BOLD),
        active_color=TIRKIZNA,
        on_change=promeni_koristi_broj,
    )
    cb_mail = ft.Checkbox(
        label="Koristi postojeći mail",
        label_style=ft.TextStyle(color="black", size=12, weight=ft.FontWeight.BOLD),
        active_color=TIRKIZNA,
        on_change=promeni_koristi_mail,
    )

    kontejner_prekidac = ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=35)
    kontejner_polja = ft.Column(spacing=10)

    def osvezi_prekidac_i_polja():
        if not je_izmena:
            kontejner_prekidac.controls = [
                ft.GestureDetector(
                    on_tap=lambda e: postavi_tip("putovanje"),
                    content=ft.Container(
                        width=54,
                        height=38,
                        bgcolor=TIRKIZNA if izabrani_tip == "putovanje" else "#D8D8D8",
                        border_radius=19,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Icon(
                            ft.Icons.DIRECTIONS_CAR,
                            color="white" if izabrani_tip == "putovanje" else TIRKIZNA,
                            size=26,
                        ),
                    ),
                ),
                ft.GestureDetector(
                    on_tap=lambda e: postavi_tip("smestaj"),
                    content=ft.Container(
                        width=54,
                        height=38,
                        bgcolor=TIRKIZNA if izabrani_tip == "smestaj" else "#D8D8D8",
                        border_radius=19,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Icon(
                            ft.Icons.LOCATION_ON,
                            color="white" if izabrani_tip == "smestaj" else TIRKIZNA,
                            size=26,
                        ),
                    ),
                ),
            ]

        lista_elemenata = [okvir_naslov]

        if izabrani_tip == "putovanje":
            lista_elemenata.extend([
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Container(expand=True, content=okvir_od),
                        ft.Container(expand=True, content=okvir_do),
                    ],
                ),
                okvir_vreme,
                okvir_auto,
            ])
        else:
            lista_elemenata.append(okvir_adresa)

        lista_elemenata.append(okvir_telefon)
        if not je_izmena:
            lista_elemenata.append(cb_broj)

        lista_elemenata.append(okvir_email)
        if not je_izmena:
            lista_elemenata.append(cb_mail)

        lista_elemenata.append(okvir_opis)
        kontejner_polja.controls = lista_elemenata
    def postavi_tip(novi_tip):
        nonlocal izabrani_tip
        izabrani_tip = novi_tip
        osvezi_prekidac_i_polja()
        page.update()

    def izadji_iz_forme(e=None):
        if postavi_vidljivost_menija:
            postavi_vidljivost_menija(True)
        vrati_nazad()

    def sacuvaj_ili_objavi(e):
        if postavi_vidljivost_menija:
            postavi_vidljivost_menija(True)
        naslov_v = (tf_naslov.value or "").strip()
        if not naslov_v:
            poruka_greske.value = "Unesite naslov oglasa."
            page.update()
            return

        adresa_v = (tf_adresa.value or "").strip() if izabrani_tip == "smestaj" else None
        od_v = (tf_od.value or "").strip() if izabrani_tip == "putovanje" else None
        do_v = (tf_do.value or "").strip() if izabrani_tip == "putovanje" else None
        vreme_v = (tf_vreme.value or "").strip() if izabrani_tip == "putovanje" else None
        auto_v = (tf_auto.value or "").strip() if izabrani_tip == "putovanje" else None
        tel_v = (tf_telefon.value or "").strip()
        mail_v = (tf_email.value or "").strip()
        opis_v = (tf_opis.value or "").strip()
        spojene_slike = spoji_slike(lista_slika_b64)

        if je_izmena:
            izmeni_oglas(oglas["id"], naslov_v, adresa_v, od_v, do_v, vreme_v, auto_v, tel_v, mail_v, opis_v, spojene_slike)
        else:
            danas = datetime.now().strftime("%d.%m.%Y.")
            dodaj_oglas(korisnik["id"], izabrani_tip, naslov_v, adresa_v, od_v, do_v, vreme_v, auto_v, tel_v, mail_v, opis_v, danas, spojene_slike)

        vrati_nazad()

    def potvrdi_brisanje_oglasa(e):
        def izvrsi(ev):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            obrisi_oglas(oglas["id"])
            page.pop_dialog()
            vrati_nazad()

        dijalog = ft.AlertDialog(
            title=ft.Text("Brisanje oglasa", weight=ft.FontWeight.BOLD),
            content=ft.Text("Da li ste sigurni da želite da obrišete ovaj oglas?"),
            actions=[
                ft.TextButton("Odustani", on_click=lambda ev: page.pop_dialog()),
                ft.TextButton("Obriši", on_click=izvrsi),
            ],
        )
        page.show_dialog(dijalog)

    osvezi_prekidac_i_polja()

    donja_dugmad = []
    if je_izmena:
        donja_dugmad.append(
            ft.GestureDetector(
                on_tap=potvrdi_brisanje_oglasa,
                content=ft.Container(
                    width=130,
                    height=40,
                    border=ft.Border.all(1.5, "black"),
                    border_radius=20,
                    alignment=ft.Alignment(0, 0),
                    content=ft.Text("Obriši oglas", size=13, weight=ft.FontWeight.BOLD, color="red"),
                ),
            )
        )

    donja_dugmad.append(
        ft.GestureDetector(
            on_tap=sacuvaj_ili_objavi,
            content=ft.Container(
                width=130,
                height=40,
                bgcolor=TIRKIZNA,
                border_radius=20,
                alignment=ft.Alignment(0, 0),
                content=ft.Text("Sačuvaj" if je_izmena else "Objavi", size=14, weight=ft.FontWeight.BOLD, color="black"),
            ),
        )
    )

    zaglavlje_forme = [
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.GestureDetector(
                    on_tap=izadji_iz_forme,
                    content=ft.Icon(ft.Icons.ARROW_BACK, color="black", size=26),
                ),
                ft.Text("Izmeni oglas" if je_izmena else "Novi oglas", size=22, weight=ft.FontWeight.BOLD, color="black"),
                ft.Container(width=26),
            ],
        )
    ]

    if not je_izmena:
        zaglavlje_forme.append(kontejner_prekidac)

    zaglavlje_forme.extend([
        ft.GestureDetector(
            on_tap=izaberi_slike_oglasa,
            content=kontejner_glavne_slike,
        ),
        traka_malih_slika,
    ])

    return ft.Container(
        expand=True,
        padding=ft.Padding.only(left=20, right=20, top=10, bottom=5),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=[
                *zaglavlje_forme,
                kontejner_polja,
                poruka_greske,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_AROUND if je_izmena else ft.MainAxisAlignment.CENTER,
                    controls=donja_dugmad,
                ),
                ft.Container(height=10),
            ],
        ),
    )
