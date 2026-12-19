import base64
import io
import flet as ft
from PIL import Image, ImageOps

RAZDELNIK = "|||"

def fajl_u_base64(putanja: str) -> str:
    with Image.open(putanja) as img:
        img = img.convert("RGB")
        img.thumbnail((800, 800))
        bafer = io.BytesIO()
        img.save(bafer, format="JPEG", quality=80)
        return base64.b64encode(bafer.getvalue()).decode("utf-8")

def bajtovi_u_base64(bajtovi: bytes) -> str:
    with Image.open(io.BytesIO(bajtovi)) as img:
        img = ImageOps.exif_transpose(img)
        img = img.convert("RGB")
        img.thumbnail((800, 800))
        bafer = io.BytesIO()
        img.save(bafer, format="JPEG", quality=80)
        return base64.b64encode(bafer.getvalue()).decode("utf-8")

def razdvoji_slike(slika_tekst) -> list:
    if not slika_tekst:
        return []
    return [s for s in slika_tekst.split(RAZDELNIK) if s.strip()]

def spoji_slike(lista_b64: list):
    if not lista_b64:
        return None
    return RAZDELNIK.join(lista_b64)

def napravi_sliku_oglasa(slika_b64, sirina=95, visina=95, radijus=15, dodatak=None):
    TIRKIZNA = "#29C7C9"
    lista = razdvoji_slike(slika_b64)
    prva_slika = lista[0] if lista else None
    slika = ft.Image(src=f"data:image/png;base64,{prva_slika}", width=sirina, height=visina, fit="cover") if prva_slika else None

    if dodatak:
        return ft.Container(
            width=sirina,
            height=visina,
            bgcolor=TIRKIZNA,
            border_radius=radijus,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            content=ft.Stack(
                controls=[
                    slika if slika else ft.Container(),
                    ft.Container(alignment=ft.Alignment(1, 1), padding=8, content=dodatak),
                ]
            ),
        )

    return ft.Container(
        width=sirina,
        height=visina,
        bgcolor=TIRKIZNA,
        border_radius=radijus,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        content=slika,
    )

def napravi_sliku_profila(slika_b64, velicina=95, velicina_ikone=60):
    PLAVA_GLAVNA = "#3E46D6"
    TIRKIZNA = "#29C7C9"
    if slika_b64:
        return ft.Container(
            width=velicina,
            height=velicina,
            bgcolor=PLAVA_GLAVNA,
            border_radius=velicina // 2,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            content=ft.Image(src=f"data:image/png;base64,{slika_b64}", width=velicina, height=velicina, fit="cover"),
        )
    return ft.Container(
        width=velicina,
        height=velicina,
        bgcolor=PLAVA_GLAVNA,
        border_radius=velicina // 2,
        alignment=ft.Alignment(0, 0),
        content=ft.Icon(ft.Icons.PERSON, color=TIRKIZNA, size=velicina_ikone),
    )

