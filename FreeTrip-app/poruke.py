import base64
import io
import threading
import time
import flet as ft
from PIL import Image, ImageOps
from baza import dohvati_razgovore, dohvati_poruke_sa_korisnikom, posalji_poruku, dohvati_druge_admine, dohvati_korisnika_po_id
from slike_pomocnik import napravi_sliku_profila, fajl_u_base64
from javni_profil import prikazi_javni_profil

def prikazi_poruke(page: ft.Page, stanje_aplikacije: dict, direktni_sagovornik=None, osvezi_bedz_donjeg_menija=None, postavi_vidljivost_menija=None, file_picker=None):
    KARTICA_PLAVA = "#5C67E6"
    MOJA_PORUKA_PLAVA = "#3E46D6"
    TIRKIZNA = "#29C7C9"

    korisnik = stanje_aplikacije["korisnik"]
    if not korisnik:
        return ft.Container(
            expand=True,
            alignment=ft.Alignment(0, 0),
            content=ft.Text(
                "Prijavite se da biste videli poruke.",
                size=16,
                weight=ft.FontWeight.BOLD,
                color="#555555",
            ),
        )

    moj_id = korisnik["id"]
    je_admin = (korisnik.get("uloga") == "admin")
    aktivan_ekran = ["lista"]
    aktivan_sagovornik_id = [None]

    glavni_kontejner = ft.Container(
        expand=True,
        padding=ft.Padding.only(left=15, right=15, top=15, bottom=0),
    )

    def otvori_uvecanu_sliku_ceta(slika_b64):
        dijalog = ft.AlertDialog(
            bgcolor="#E6000000",
            content_padding=10,
            content=ft.Column(
                tight=True,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.END,
                        controls=[
                            ft.GestureDetector(
                                on_tap=lambda e: page.pop_dialog(),
                                content=ft.Icon(ft.Icons.CLOSE, color="white", size=28),
                            )
                        ],
                    ),
                    ft.Image(
                        src=f"data:image/jpeg;base64,{slika_b64}",
                        fit="contain",
                        width=340,
                        height=500,
                    ),
                ],
            ),
        )
        page.show_dialog(dijalog)

    def otvori_razgovor(sagovornik_id, sagovornik_ime, sagovornik_slika=None):
        aktivan_ekran[0] = "cet"
        aktivan_sagovornik_id[0] = sagovornik_id
        stanje_aplikacije["aktivni_sagovornik_id"] = sagovornik_id
        zadnje_stanje = [None]

        lista_oblacica = ft.Column(
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            auto_scroll=True,
            expand=True,
        )

        def osvezi_poruke(prisilno=False):
            sve_poruke = dohvati_poruke_sa_korisnikom(moj_id, sagovornik_id)
            if osvezi_bedz_donjeg_menija:
                osvezi_bedz_donjeg_menija()

            novo_stanje = [(p["id"], p["procitano"]) for p in sve_poruke]
            if not prisilno and novo_stanje == zadnje_stanje[0]:
                return
            zadnje_stanje[0] = novo_stanje

            lista_oblacica.controls.clear()

            for p in sve_poruke:
                je_moja = (p["posiljalac_id"] == moj_id)
                donji_red = [
                    ft.Text(
                        p["satnica"],
                        size=9,
                        color="#E0E0E0" if je_moja else "#222222",
                    ),
                ]
                if je_moja:
                    je_seen = bool(p.get("procitano"))
                    donji_red.append(
                        ft.Icon(
                            ft.Icons.DONE_ALL if je_seen else ft.Icons.CHECK,
                            size=14,
                            color=TIRKIZNA if je_seen else "#CCCCCC",
                        )
                    )

                sadrzaj_oblacica = []
                if p.get("slika"):
                    sadrzaj_oblacica.append(
                        ft.GestureDetector(
                            on_tap=lambda e, sb64=p["slika"]: otvori_uvecanu_sliku_ceta(sb64),
                            content=ft.Container(
                                border_radius=12,
                                clip_behavior=ft.ClipBehavior.HARD_EDGE,
                                content=ft.Image(
                                    src=f"data:image/jpeg;base64,{p['slika']}",
                                    width=220,
                                    height=160,
                                    fit="cover",
                                ),
                            ),
                        )
                    )

                if p.get("tekst") and not (p.get("slika") and p["tekst"] == "📷 Slika"):
                    sadrzaj_oblacica.append(
                        ft.Text(
                            p["tekst"],
                            size=13,
                            weight=ft.FontWeight.BOLD,
                            color="white" if je_moja else "black",
                        )
                    )

                sadrzaj_oblacica.append(
                    ft.Row(
                        alignment=ft.MainAxisAlignment.END,
                        spacing=4,
                        controls=donji_red,
                    )
                )

                lista_oblacica.controls.append(
                    ft.Row(
                        alignment=ft.MainAxisAlignment.END if je_moja else ft.MainAxisAlignment.START,
                        controls=[
                            ft.Container(
                                width=250,
                                bgcolor=MOJA_PORUKA_PLAVA if je_moja else TIRKIZNA,
                                border_radius=ft.BorderRadius.only(
                                    top_left=18,
                                    top_right=18,
                                    bottom_left=18 if je_moja else 4,
                                    bottom_right=4 if je_moja else 18,
                                ),
                                padding=ft.Padding.symmetric(horizontal=12, vertical=10),
                                content=ft.Column(
                                    spacing=4,
                                    controls=sadrzaj_oblacica,
                                ),
                            )
                        ],
                    )
                )

            lista_oblacica.controls.append(ft.Container(height=80))
            page.update()


        def petlja_osvezavanja_ceta():
            while aktivan_ekran[0] == "cet" and aktivan_sagovornik_id[0] == sagovornik_id:
                time.sleep(1.5)
                if aktivan_ekran[0] != "cet" or aktivan_sagovornik_id[0] != sagovornik_id:
                    break
                try:
                    osvezi_poruke(prisilno=False)
                except Exception:
                    break

        fp = file_picker if file_picker else ft.FilePicker()

        async def klik_kamera(e):
            fajlovi = await fp.pick_files(
                allow_multiple=False,
                file_type=ft.FilePickerFileType.ANY,
                with_data=True,
            )
            if fajlovi and len(fajlovi) > 0:
                f = fajlovi[0]
                try:
                    if f.bytes:
                        with Image.open(io.BytesIO(f.bytes)) as img:
                            img = ImageOps.exif_transpose(img)
                            img = img.convert("RGB")
                            img.thumbnail((800, 800))
                            bafer = io.BytesIO()
                            img.save(bafer, format="JPEG", quality=80)
                            slika_b64 = base64.b64encode(bafer.getvalue()).decode("utf-8")
                        posalji_poruku(moj_id, sagovornik_id, "📷 Slika", slika_b64)
                        osvezi_poruke(prisilno=True)
                    elif f.path:
                        slika_b64 = fajl_u_base64(f.path)
                        posalji_poruku(moj_id, sagovornik_id, "📷 Slika", slika_b64)
                        osvezi_poruke(prisilno=True)
                except Exception:
                    pass

        lebdece_polje_unos = ft.Container(
            bottom=32,
            left=0,
            right=0,
            height=44,
            bgcolor="#F0F0F0",
            border=ft.Border.all(1.5, "black"),
            border_radius=22,
            padding=ft.Padding.symmetric(horizontal=14),
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=8,
                color="#40000000",
                offset=ft.Offset(0, 3),
            ),
        )

        def na_fokus_polja(e):
            lebdece_polje_unos.bottom = 10
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(False)
            else:
                page.update()

        def na_izlaz_iz_polja(e):
            lebdece_polje_unos.bottom = 32
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            else:
                page.update()

        tf_poruka = ft.TextField(
            hint_text="Napiši poruku...",
            hint_style=ft.TextStyle(color="#666666", size=13, weight=ft.FontWeight.BOLD),
            text_style=ft.TextStyle(color="black", size=13, weight=ft.FontWeight.BOLD),
            border=ft.InputBorder.NONE,
            expand=True,
            on_focus=na_fokus_polja,
            on_blur=na_izlaz_iz_polja,
        )

        def posalji_klik(e):
            tekst = (tf_poruka.value or "").strip()
            if tekst:
                posalji_poruku(moj_id, sagovornik_id, tekst, None)
                tf_poruka.value = ""
                osvezi_poruke(prisilno=True)

        tf_poruka.on_submit = posalji_klik

        lebdece_polje_unos.content = ft.Row(
            spacing=8,
            controls=[
                ft.GestureDetector(
                    on_tap=klik_kamera,
                    content=ft.Icon(ft.Icons.CAMERA_ALT, color=TIRKIZNA, size=24),
                ),
                tf_poruka,
                ft.GestureDetector(
                    on_tap=posalji_klik,
                    content=ft.Icon(ft.Icons.SEND, color=TIRKIZNA, size=24),
                ),
            ],
        )

        def vrati_se_nazad(e):
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)
            prikazi_listu_razgovora()

        def otvori_profil_sagovornika(e):
            if not je_admin:
                return
            podaci_sag = dohvati_korisnika_po_id(sagovornik_id)
            if not podaci_sag or podaci_sag.get("uloga") == "admin":
                return
            aktivan_ekran[0] = "profil_korisnika"
            stanje_aplikacije["aktivni_sagovornik_id"] = None
            if postavi_vidljivost_menija:
                postavi_vidljivost_menija(True)

            def nazad_u_cet():
                podaci_osvezeni = dohvati_korisnika_po_id(sagovornik_id)
                if not podaci_osvezeni:
                    prikazi_listu_razgovora()
                else:
                    novo_ime = f"{podaci_osvezeni['ime']} {podaci_osvezeni['prezime']}".strip()
                    otvori_razgovor(sagovornik_id, novo_ime, podaci_osvezeni.get("slika"))

            glavni_kontejner.content = prikazi_javni_profil(
                page,
                sagovornik_id,
                stanje_aplikacije,
                nazad_u_cet,
                None,
                admin_mod=True,
            )
            page.update()

        glavni_kontejner.content = ft.Column(
            expand=True,
            spacing=8,
            controls=[
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.GestureDetector(
                            on_tap=vrati_se_nazad,
                            content=ft.Icon(ft.Icons.ARROW_BACK, color="black", size=26),
                        ),
                        ft.GestureDetector(
                            on_tap=otvori_profil_sagovornika,
                            content=ft.Row(
                                spacing=12,
                                controls=[
                                    napravi_sliku_profila(sagovornik_slika, 42, 24),
                                    ft.Text(sagovornik_ime, size=18, weight=ft.FontWeight.BOLD, color="black"),
                                ],
                            ),
                        ),
                    ],
                ),
                ft.Divider(height=4, thickness=1, color="#CCCCCC"),
                ft.Stack(
                    expand=True,
                    controls=[
                        lista_oblacica,
                        lebdece_polje_unos,
                    ],
                ),
            ],
        )
        osvezi_poruke(prisilno=True)
        threading.Thread(target=petlja_osvezavanja_ceta, daemon=True).start()
    def prikazi_listu_razgovora():
        aktivan_ekran[0] = "lista"
        aktivan_sagovornik_id[0] = None
        stanje_aplikacije["aktivni_sagovornik_id"] = None
        zadnje_stanje_liste = [None]

        lista_elemenata = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)

        def osvezi_listu(prisilno=False):
            if osvezi_bedz_donjeg_menija:
                osvezi_bedz_donjeg_menija()
            razgovori = dohvati_razgovore(moj_id)
            novo_stanje = [(r["sagovornik_id"], r["poslednja_poruka"], r["neprocitano"]) for r in razgovori]
            if not prisilno and novo_stanje == zadnje_stanje_liste[0]:
                return
            zadnje_stanje_liste[0] = novo_stanje

            lista_elemenata.controls.clear()

            if je_admin:
                drugi_admini = dohvati_druge_admine(moj_id)
                if drugi_admini:
                    ikonice_admina = []
                    for adm in drugi_admini:
                        ikonice_admina.append(
                            ft.GestureDetector(
                                on_tap=lambda e, aid=adm["id"], aime=adm["ime_prezime"], aslika=adm.get("slika"): otvori_razgovor(aid, aime, aslika),
                                content=ft.Column(
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    spacing=4,
                                    controls=[
                                        napravi_sliku_profila(adm.get("slika"), 48, 28),
                                        ft.Text(adm["ime_prezime"], size=11, weight=ft.FontWeight.BOLD, color="black"),
                                    ],
                                ),
                            )
                        )
                    lista_elemenata.controls.extend([
                        ft.Text("Admin tim", size=16, weight=ft.FontWeight.BOLD, color="black"),
                        ft.Row(spacing=16, scroll=ft.ScrollMode.AUTO, controls=ikonice_admina),
                        ft.Divider(height=6, thickness=1, color="#CCCCCC"),
                    ])

            if not razgovori:
                lista_elemenata.controls.append(
                    ft.Container(
                        padding=ft.Padding.only(top=110),
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text(
                            "Nemate još nijednu poruku.",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color="#555555",
                        ),
                    )
                )
            else:
                for r in razgovori:
                    je_kolega_admin = (r.get("sagovornik_uloga") == "admin")
                    oznaka = " (Admin)" if je_kolega_admin else ""
                    neproc = r.get("neprocitano") or 0

                    desni_deo = [
                        ft.Text(r["vreme_poruke"], size=10, weight=ft.FontWeight.BOLD, color="black"),
                    ]
                    if neproc > 0:
                        desni_deo.append(
                            ft.Container(
                                width=22,
                                height=22,
                                bgcolor=TIRKIZNA,
                                border_radius=11,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Text(str(neproc), size=11, weight=ft.FontWeight.BOLD, color="black"),
                            )
                        )

                    lista_elemenata.controls.append(
                        ft.GestureDetector(
                            on_tap=lambda e, sid=r["sagovornik_id"], sime=r["sagovornik_ime"], sslika=r.get("sagovornik_slika"): otvori_razgovor(sid, sime, sslika),
                            content=ft.Container(
                                bgcolor=KARTICA_PLAVA,
                                border_radius=25,
                                padding=14,
                                content=ft.Row(
                                    spacing=14,
                                    controls=[
                                        napravi_sliku_profila(r.get("sagovornik_slika"), 58, 34),
                                        ft.Column(
                                            expand=True,
                                            spacing=4,
                                            controls=[
                                                ft.Text(f"{r['sagovornik_ime']}{oznaka}", size=16, weight=ft.FontWeight.BOLD, color="black"),
                                                ft.Text(
                                                    r["poslednja_poruka"],
                                                    size=12,
                                                    weight=ft.FontWeight.BOLD,
                                                    color="white" if neproc > 0 else "#1A1A1A",
                                                    max_lines=1,
                                                    overflow=ft.TextOverflow.ELLIPSIS,
                                                ),
                                            ],
                                        ),
                                        ft.Column(
                                            horizontal_alignment=ft.CrossAxisAlignment.END,
                                            spacing=4,
                                            controls=desni_deo,
                                        ),
                                    ],
                                ),
                            ),
                        )
                    )

            glavni_kontejner.content = lista_elemenata
            page.update()

        def petlja_osvezavanja_liste():
            while aktivan_ekran[0] == "lista":
                time.sleep(2)
                if aktivan_ekran[0] != "lista":
                    break
                try:
                    osvezi_listu(prisilno=False)
                except Exception:
                    break

        osvezi_listu(prisilno=True)
        threading.Thread(target=petlja_osvezavanja_liste, daemon=True).start()

    if direktni_sagovornik:
        otvori_razgovor(
            direktni_sagovornik["id"],
            direktni_sagovornik["ime"],
            direktni_sagovornik.get("slika"),
        )
    else:
        prikazi_listu_razgovora()

    return glavni_kontejner

