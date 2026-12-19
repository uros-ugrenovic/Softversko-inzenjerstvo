import urllib.parse
from datetime import datetime
import flet as ft
import flet_map as map
from geopy.geocoders import Nominatim
from baza import dohvati_oglas_po_id, dohvati_recenzije, dodaj_recenziju, promeni_omiljeno_u_bazi, korisnik_vec_ocenio, obrisi_recenziju, dohvati_statistiku_ocena, oceni_oglas_u_bazi
from slike_pomocnik import napravi_sliku_oglasa, napravi_sliku_profila, razdvoji_slike
from forma_oglasa import prikazi_formu_oglasa
from javni_profil import prikazi_javni_profil

geolokator = Nominatim(user_agent="freetrip_app")

def nadji_koordinate(mesto: str):
    if not mesto:
        return 44.8125, 20.4612
    try:
        lok = geolokator.geocode(f"{mesto}, Serbia", timeout=3)
        if lok:
            return lok.latitude, lok.longitude
    except Exception:
        pass
    return 44.8125, 20.4612

def prikazi_detalje_oglasa(page: ft.Page, oglas_id: int, stanje_aplikacije: dict, vrati_nazad, otvori_cet=None):
    PLAVA_GLAVNA = "#3E46D6"
    KARTICA_PLAVA = "#5C67E6"
    TIRKIZNA = "#29C7C9"
    TAMNO_PLAVA = "#0D166B"

    korisnik = stanje_aplikacije["korisnik"]
    korisnik_id = korisnik["id"] if korisnik else None
    je_admin = bool(korisnik and korisnik.get("uloga") == "admin")
    aktivni_oglas_id = [oglas_id]

    dugme_kat = stanje_aplikacije.get("dugme_kategorija")
    dugme_svi_oglasi = stanje_aplikacije.get("dugme_svi_oglasi")
    bilo_vidljivo = bool(dugme_kat.visible) if dugme_kat else False
    if dugme_kat:
        dugme_kat.visible = False

    def nazad_iz_detalja(e=None):
        if dugme_svi_oglasi:
            dugme_svi_oglasi.visible = False
        if dugme_kat and bilo_vidljivo:
            dugme_kat.visible = True
        vrati_nazad()

    glavni_kontejner = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=18, right=18, top=10, bottom=5),
    )

    async def otvori_mapu_u_pregledacu(oglas):
        osnova = "https:" + "//www.google." + "com/maps/"
        if oglas["tip"] == "putovanje":
            od_m = urllib.parse.quote(oglas.get("od_mesto") or "", safe="")
            do_m = urllib.parse.quote(oglas.get("do_mesto") or "", safe="")
            url = osnova + "dir/" + od_m + "/" + do_m
        else:
            adr = urllib.parse.quote(oglas.get("adresa") or "", safe="")
            url = osnova + "search/" + adr
        await ft.UrlLauncher().launch_url(url)

    def napravi_interaktivnu_mapu(oglas):
        plocice_url = "https:" + "//server.arcgisonline." + "com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"
        slojevi = [
            map.TileLayer(
                url_template=plocice_url,
            )
        ]

        if oglas["tip"] == "putovanje":
            lat1, lon1 = nadji_koordinate(oglas.get("od_mesto"))
            lat2, lon2 = nadji_koordinate(oglas.get("do_mesto"))
            centar_lat = (lat1 + lat2) / 2
            centar_lon = (lon1 + lon2) / 2
            zum = 7.0

            slojevi.append(
                map.PolylineLayer(
                    polylines=[
                        map.PolylineMarker(
                            border_stroke_width=4,
                            border_color=PLAVA_GLAVNA,
                            coordinates=[
                                map.MapLatitudeLongitude(lat1, lon1),
                                map.MapLatitudeLongitude(lat2, lon2),
                            ],
                        )
                    ]
                )
            )
            slojevi.append(
                map.MarkerLayer(
                    markers=[
                        map.Marker(
                            content=ft.Icon(ft.Icons.LOCATION_ON, color=PLAVA_GLAVNA, size=34),
                            coordinates=map.MapLatitudeLongitude(lat1, lon1),
                        ),
                        map.Marker(
                            content=ft.Icon(ft.Icons.FLAG, color="red", size=32),
                            coordinates=map.MapLatitudeLongitude(lat2, lon2),
                        ),
                    ]
                )
            )
        else:
            lat, lon = nadji_koordinate(oglas.get("adresa"))
            centar_lat, centar_lon = lat, lon
            zum = 14.0

            slojevi.append(
                map.MarkerLayer(
                    markers=[
                        map.Marker(
                            content=ft.Icon(ft.Icons.LOCATION_ON, color="red", size=36),
                            coordinates=map.MapLatitudeLongitude(lat, lon),
                        )
                    ]
                )
            )

        return map.Map(
            expand=True,
            initial_center=map.MapLatitudeLongitude(centar_lat, centar_lon),
            initial_zoom=zum,
            layers=slojevi,
        )

    def otvori_profil_autora(autor_id, je_admin_pogled=False):
        if dugme_svi_oglasi:
            dugme_svi_oglasi.visible = False

        def otvori_drugi_oglas_autora(novi_oid):
            aktivni_oglas_id[0] = novi_oid
            osvezi_prikaz()

        glavni_kontejner.content = prikazi_javni_profil(
            page,
            autor_id,
            stanje_aplikacije,
            osvezi_prikaz,
            otvori_drugi_oglas_autora,
            admin_mod=je_admin_pogled,
        )
        page.update()

    def osvezi_prikaz():
        oglas = dohvati_oglas_po_id(aktivni_oglas_id[0], korisnik_id)
        if not oglas:
            nazad_iz_detalja()
            return

        if dugme_svi_oglasi:
            dugme_svi_oglasi.visible = True
            dugme_svi_oglasi.on_tap = lambda e, aid=oglas["korisnik_id"]: otvori_profil_autora(aid, False)

        je_moj_oglas = (korisnik_id is not None and korisnik_id == oglas["korisnik_id"])
        sve_slike = razdvoji_slike(oglas.get("slika"))
        trenutni_indeks_slike = 0

        def otvori_uvecanu_sliku(e):
            if not sve_slike:
                return
            uvecana_slika = ft.Image(
                src=f"data:image/png;base64,{sve_slike[trenutni_indeks_slike]}",
                fit="contain",
                width=350,
                height=520,
            )
            brojac_dijalog = ft.Text(
                f"{trenutni_indeks_slike + 1} / {len(sve_slike)}" if len(sve_slike) > 1 else "",
                color="white",
                size=13,
                weight=ft.FontWeight.BOLD,
            )

            def promeni_u_dijalogu(pomeraj):
                prikazi_sliku_na_indeksu(trenutni_indeks_slike + pomeraj)
                uvecana_slika.src = f"data:image/png;base64,{sve_slike[trenutni_indeks_slike]}"
                brojac_dijalog.value = f"{trenutni_indeks_slike + 1} / {len(sve_slike)}"
                uvecana_slika.update()
                brojac_dijalog.update()

            kontrole_dijaloga = [
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        brojac_dijalog,
                        ft.GestureDetector(
                            on_tap=lambda ev: page.pop_dialog(),
                            content=ft.Icon(ft.Icons.CLOSE, color="white", size=28),
                        ),
                    ],
                ),
                uvecana_slika,
            ]

            if len(sve_slike) > 1:
                kontrole_dijaloga.append(
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_AROUND,
                        controls=[
                            ft.GestureDetector(
                                on_tap=lambda ev: promeni_u_dijalogu(-1),
                                content=ft.Icon(ft.Icons.CHEVRON_LEFT, color="white", size=36),
                            ),
                            ft.GestureDetector(
                                on_tap=lambda ev: promeni_u_dijalogu(1),
                                content=ft.Icon(ft.Icons.CHEVRON_RIGHT, color="white", size=36),
                            ),
                        ],
                    )
                )

            dijalog_slika = ft.AlertDialog(
                bgcolor="#E6000000",
                content_padding=10,
                content=ft.Column(
                    tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=kontrole_dijaloga,
                ),
            )
            page.show_dialog(dijalog_slika)

        slika_prikaz = ft.GestureDetector(
            on_tap=otvori_uvecanu_sliku,
            content=ft.Container(
                content=napravi_sliku_oglasa(sve_slike[0] if sve_slike else None, 354, 195, 22)
            ),
        )
        oznaka_broja_slike = ft.Text(
            f"1 / {len(sve_slike)}" if len(sve_slike) > 1 else "",
            size=11,
            weight=ft.FontWeight.BOLD,
            color="white",
        )

        def prikazi_sliku_na_indeksu(novi_indeks):
            nonlocal trenutni_indeks_slike
            if not sve_slike:
                return
            trenutni_indeks_slike = novi_indeks % len(sve_slike)
            slika_prikaz.content.content = napravi_sliku_oglasa(sve_slike[trenutni_indeks_slike], 354, 195, 22)
            oznaka_broja_slike.value = f"{trenutni_indeks_slike + 1} / {len(sve_slike)}"
            slika_prikaz.update()
            oznaka_broja_slike.update()

        def na_prevlacenje_slike(e: ft.DragEndEvent):
            if len(sve_slike) <= 1:
                return
            if e.primary_velocity and e.primary_velocity < -100:
                prikazi_sliku_na_indeksu(trenutni_indeks_slike + 1)
            elif e.primary_velocity and e.primary_velocity > 100:
                prikazi_sliku_na_indeksu(trenutni_indeks_slike - 1)

        if len(sve_slike) > 1:
            slajder_kontrola = ft.GestureDetector(
                on_horizontal_drag_end=na_prevlacenje_slike,
                content=ft.Stack(
                    width=354,
                    height=195,
                    controls=[
                        slika_prikaz,
                        ft.Container(
                            left=8,
                            top=82,
                            content=ft.GestureDetector(
                                on_tap=lambda e: prikazi_sliku_na_indeksu(trenutni_indeks_slike - 1),
                                content=ft.Container(
                                    width=30,
                                    height=30,
                                    bgcolor="#80000000",
                                    border_radius=15,
                                    alignment=ft.Alignment(0, 0),
                                    content=ft.Icon(ft.Icons.CHEVRON_LEFT, color="white", size=22),
                                ),
                            ),
                        ),
                        ft.Container(
                            right=8,
                            top=82,
                            content=ft.GestureDetector(
                                on_tap=lambda e: prikazi_sliku_na_indeksu(trenutni_indeks_slike + 1),
                                content=ft.Container(
                                    width=30,
                                    height=30,
                                    bgcolor="#80000000",
                                    border_radius=15,
                                    alignment=ft.Alignment(0, 0),
                                    content=ft.Icon(ft.Icons.CHEVRON_RIGHT, color="white", size=22),
                                ),
                            ),
                        ),
                        ft.Container(
                            bottom=8,
                            right=10,
                            bgcolor="#80000000",
                            border_radius=10,
                            padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                            content=oznaka_broja_slike,
                        ),
                    ],
                ),
            )
        else:
            slajder_kontrola = slika_prikaz

        galerija_elemenata = [
            ft.Container(alignment=ft.Alignment(0, 0), content=slajder_kontrola)
        ]

        recenzije = dohvati_recenzije(aktivni_oglas_id[0])
        prosek, broj_ocena = dohvati_statistiku_ocena(aktivni_oglas_id[0])
        vec_je_ocenio = korisnik_vec_ocenio(aktivni_oglas_id[0], korisnik_id)

        ikona_srca = ft.Icon(
            ft.Icons.FAVORITE,
            color=TAMNO_PLAVA if oglas["omiljeno"] else TIRKIZNA,
            size=30,
        )

        def klik_srce(e):
            if not korisnik_id or je_moj_oglas:
                return
            novi_status = promeni_omiljeno_u_bazi(aktivni_oglas_id[0], korisnik_id)
            ikona_srca.color = TAMNO_PLAVA if novi_status else TIRKIZNA
            ikona_srca.update()

        def napravi_zvezdice(broj_zvezdica, velicina=16):
            return ft.Row(
                spacing=2,
                controls=[
                    ft.Icon(
                        ft.Icons.STAR if i <= broj_zvezdica else ft.Icons.STAR_BORDER,
                        color=TIRKIZNA,
                        size=velicina,
                    )
                    for i in range(1, 6)
                ],
            )

        def otvori_dijalog_ocenjivanja(e):
            odabrana_ocena = [5]
            red_zvezdica = ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=6)

            def osvezi_zvezde_dijaloga():
                red_zvezdica.controls = [
                    ft.GestureDetector(
                        on_tap=lambda ev, oc=i: postavi_zvezdu(oc),
                        content=ft.Icon(
                            ft.Icons.STAR if i <= odabrana_ocena[0] else ft.Icons.STAR_BORDER,
                            color=TIRKIZNA,
                            size=34,
                        ),
                    )
                    for i in range(1, 6)
                ]

            def postavi_zvezdu(nova):
                odabrana_ocena[0] = nova
                osvezi_zvezde_dijaloga()
                red_zvezdica.update()

            osvezi_zvezde_dijaloga()

            def potvrdi_ocenu(ev):
                danas = datetime.now().strftime("%d.%m.%Y.")
                oceni_oglas_u_bazi(aktivni_oglas_id[0], korisnik_id, odabrana_ocena[0], danas)
                page.pop_dialog()
                osvezi_prikaz()

            dijalog_ocena = ft.AlertDialog(
                bgcolor="#F0F0F0",
                title=ft.Text("Ocenite oglas", size=18, weight=ft.FontWeight.BOLD, color="black", text_align=ft.TextAlign.CENTER),
                content=ft.Column(
                    tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=14,
                    controls=[
                        red_zvezdica,
                        ft.GestureDetector(
                            on_tap=potvrdi_ocenu,
                            content=ft.Container(
                                width=120,
                                height=38,
                                bgcolor=TIRKIZNA,
                                border_radius=19,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Text("Potvrdi", size=14, weight=ft.FontWeight.BOLD, color="black"),
                            ),
                        ),
                    ],
                ),
            )
            page.show_dialog(dijalog_ocena)

        moze_da_oceni = (korisnik_id is not None and not je_admin and not je_moj_oglas and not vec_je_ocenio)
        dugme_oceni = ft.GestureDetector(
            visible=moze_da_oceni,
            on_tap=otvori_dijalog_ocenjivanja,
            content=ft.Container(
                width=90,
                height=32,
                bgcolor=TIRKIZNA,
                border_radius=16,
                alignment=ft.Alignment(0, 0),
                content=ft.Text("Oceni", size=13, weight=ft.FontWeight.BOLD, color="black"),
            ),
        )

        tf_komentar = ft.TextField(
            hint_text="Ostavi komentar...",
            hint_style=ft.TextStyle(color="#666666", size=12, weight=ft.FontWeight.BOLD),
            text_style=ft.TextStyle(color="black", size=12, weight=ft.FontWeight.BOLD),
            border=ft.InputBorder.NONE,
            expand=True,
        )

        def posalji_komentar(e):
            if not korisnik_id or je_moj_oglas or je_admin:
                return
            tekst = (tf_komentar.value or "").strip()
            if tekst:
                danas = datetime.now().strftime("%d.%m.%Y.")
                dodaj_recenziju(aktivni_oglas_id[0], korisnik_id, 0, tekst, danas)
                osvezi_prikaz()

        def ukloni_komentar(rec_id):
            obrisi_recenziju(rec_id)
            osvezi_prikaz()

        detalji_polja = [
            ft.Text(oglas["naslov"], size=22, weight=ft.FontWeight.BOLD, color="black"),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.GestureDetector(
                        on_tap=lambda e, aid=oglas["korisnik_id"]: otvori_profil_autora(aid, True) if je_admin else None,
                        content=ft.Row(
                            spacing=10,
                            controls=[
                                napravi_sliku_profila(oglas.get("autor_slika"), 42, 26),
                                ft.Text(oglas["autor"], size=16, weight=ft.FontWeight.BOLD, color="black"),
                            ],
                        ),
                    ),
                    ft.GestureDetector(
                        visible=(not je_admin and not je_moj_oglas and korisnik_id is not None),
                        on_tap=lambda e: otvori_cet(oglas["korisnik_id"], oglas["autor"], oglas.get("autor_slika")) if otvori_cet else None,
                        content=ft.Container(
                            width=85,
                            height=30,
                            bgcolor=PLAVA_GLAVNA,
                            border_radius=15,
                            alignment=ft.Alignment(0, 0),
                            content=ft.Text("Poruka", color="white", size=12, weight=ft.FontWeight.BOLD),
                        ),
                    ),
                ],
            ),
            ft.Text(f"Telefon: {oglas.get('telefon') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
            ft.Text(f"Mail: {oglas.get('email') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
        ]
        if oglas["tip"] == "putovanje":
            detalji_polja.extend([
                ft.Text(f"Vreme polaska: {oglas.get('vreme_polaska') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Automobil: {oglas.get('marka_auta') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Ruta: {oglas.get('od_mesto')} - {oglas.get('do_mesto')}", size=12, weight=ft.FontWeight.BOLD, color="black"),
            ])
        else:
            detalji_polja.append(
                ft.Text(f"Adresa: {oglas.get('adresa') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black")
            )

        detalji_polja.extend([
            ft.Text(f"Opis:\n{oglas.get('opis') or '-'}", size=12, weight=ft.FontWeight.BOLD, color="black"),
            ft.Container(
                height=190,
                border=ft.Border.all(1.5, "black"),
                border_radius=20,
                clip_behavior=ft.ClipBehavior.HARD_EDGE,
                content=ft.Stack(
                    controls=[
                        napravi_interaktivnu_mapu(oglas),
                        ft.Container(
                            bottom=10,
                            right=10,
                            content=ft.GestureDetector(
                                on_tap=lambda e, o=oglas: otvori_mapu_u_pregledacu(o),
                                content=ft.Container(
                                    width=110,
                                    height=30,
                                    bgcolor=PLAVA_GLAVNA,
                                    border_radius=15,
                                    alignment=ft.Alignment(0, 0),
                                    content=ft.Text("Otvori mapu", color="white", size=11, weight=ft.FontWeight.BOLD),
                                ),
                            ),
                        ),
                    ],
                ),
            ),
        ])

        lista_komentara = []
        for rec in recenzije:
            donji_desni_red = [
                ft.Text(rec.get("datum") or "", size=10, weight=ft.FontWeight.BOLD, color="#222222"),
            ]
            if je_admin or (korisnik_id is not None and rec.get("korisnik_id") == korisnik_id):
                donji_desni_red.append(
                    ft.GestureDetector(
                        on_tap=lambda e, rid=rec["id"]: ukloni_komentar(rid),
                        content=ft.Icon(ft.Icons.DELETE, color="red", size=18),
                    )
                )

            data_ocena = rec.get("ocena_korisnika") or 0
            lista_komentara.append(
                ft.Container(
                    bgcolor=KARTICA_PLAVA,
                    border_radius=22,
                    padding=12,
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=8,
                                        controls=[
                                            napravi_sliku_profila(rec.get("autor_slika"), 34, 20),
                                            ft.Text(rec["autor"], size=14, weight=ft.FontWeight.BOLD, color="black"),
                                        ],
                                    ),
                                    napravi_zvezdice(data_ocena, 16) if data_ocena > 0 else ft.Container(),
                                ],
                            ),
                            ft.Text(rec["komentar"], size=12, weight=ft.FontWeight.BOLD, color="black"),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.END,
                                spacing=8,
                                controls=donji_desni_red,
                            ),
                        ],
                    ),
                )
            )

        elementi_strane = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.GestureDetector(
                        on_tap=nazad_iz_detalja,
                        content=ft.Icon(ft.Icons.ARROW_BACK, color="black", size=28),
                    ),
                    ft.GestureDetector(
                        visible=(not je_moj_oglas),
                        on_tap=klik_srce,
                        content=ikona_srca,
                    ),
                ],
            ),
            *galerija_elemenata,
            *detalji_polja,
            ft.Divider(height=12, thickness=1, color="#CCCCCC"),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(f"Ocena: {prosek}/5 ({broj_ocena})", size=16, weight=ft.FontWeight.BOLD, color="black"),
                    dugme_oceni,
                ],
            ),
            ft.Container(
                visible=(not je_moj_oglas and not je_admin),
                height=42,
                border=ft.Border.all(1.5, "black"),
                border_radius=21,
                padding=ft.Padding.symmetric(horizontal=14),
                content=ft.Row(
                    controls=[
                        tf_komentar,
                        ft.GestureDetector(
                            on_tap=posalji_komentar,
                            content=ft.Icon(ft.Icons.SEND, color=TIRKIZNA, size=22),
                        ),
                    ],
                ),
            ),
            *lista_komentara,
        ]

        if je_admin:
            elementi_strane.append(
                ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    controls=[
                        ft.GestureDetector(
                            on_tap=lambda e, o=oglas: setattr(
                                glavni_kontejner,
                                "content",
                                prikazi_formu_oglasa(page, stanje_aplikacije, osvezi_prikaz, o),
                            ) or glavni_kontejner.update(),
                            content=ft.Container(
                                width=95,
                                height=34,
                                bgcolor=TIRKIZNA,
                                border_radius=17,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Text("Izmeni", size=13, weight=ft.FontWeight.BOLD, color="black"),
                            ),
                        )
                    ],
                )
            )

        elementi_strane.append(ft.Container(height=10))

        glavni_kontejner.content = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=elementi_strane,
        )
        page.update()

    osvezi_prikaz()
    return glavni_kontejner
