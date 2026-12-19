import flet as ft

TACAN_PREVOD = {
    "Pretraga...": "Search...",
    "Putovanje": "Travel",
    "Smeštaj": "Accommodation",
    "Svi oglasi": "All listings",
    "Izaberi kategoriju": "Select category",
    "Lokacija:": "Location:",
    "Poruka": "Message",
    "Otvori mapu": "Open map",
    "Oceni": "Rate",
    "Ocenite oglas": "Rate this listing",
    "Potvrdi": "Confirm",
    "Ostavi komentar...": "Leave a comment...",
    "Izmeni": "Edit",
    "Prijavi se": "Log in",
    "Registruj se": "Sign up",
    "E-mail:": "Email:",
    "Lozinka:": "Password:",
    "Ime:": "First name:",
    "Prezime:": "Last name:",
    "Telefon:": "Phone:",
    "Nemate nalog? ": "Don't have an account? ",
    "Napravi nalog.": "Create an account.",
    "Već imate nalog? ": "Already have an account? ",
    "Prijavi se.": "Log in.",
    "Unesite e-mail i lozinku.": "Enter email and password.",
    "Pogrešan e-mail ili lozinka.": "Incorrect email or password.",
    "Popunite sva obavezna polja.": "Fill in all required fields.",
    "Lozinke se ne poklapaju.": "Passwords do not match.",
    "Korisnik sa ovim e-mailom već postoji.": "A user with this email already exists.",
    "Moj profil": "My profile",
    "Admin profil": "Admin profile",
    "Odjavi se": "Log out",
    "Podešavanje profila": "Profile settings",
    "Moji oglasi": "My listings",
    "Ime i prezime..": "Full name..",
    "Lokacija..": "Location..",
    "Telefon..": "Phone..",
    "E-mail..": "Email..",
    "Ukloni sliku": "Remove photo",
    "Promeni lozinku": "Change password",
    "Prijavi problem": "Report a problem",
    "Obriši profil": "Delete profile",
    "Ime i e-mail su obavezni.": "Name and email are required.",
    "Ovaj e-mail je već zauzet.": "This email is already taken.",
    "Trenutna lozinka": "Current password",
    "Nova lozinka": "New password",
    "Ponovljena lozinka": "Confirm password",
    "Slaba": "Weak",
    "Jaka": "Strong",
    "Veoma jaka": "Very strong",
    "Sačuvaj": "Save",
    "Popunite sva polja.": "Fill in all fields.",
    "Nove lozinke se ne poklapaju.": "New passwords do not match.",
    "Trenutna lozinka nije tačna.": "Current password is incorrect.",
    "Prijavi problem:": "Report a problem:",
    "Prijavi": "Report",
    "Brisanje profila": "Delete profile",
    "Da li ste sigurni da želite trajno da obrišete svoj profil?": "Are you sure you want to permanently delete your profile?",
    "Odustani": "Cancel",
    "Obriši": "Delete",
    "Novi oglas": "New listing",
    "Izmeni oglas": "Edit listing",
    "Naslov oglasa..": "Listing title..",
    "Adresa..": "Address..",
    "Od..": "From..",
    "Do..": "To..",
    "Vreme polaska..": "Departure time..",
    "Marka automobila..": "Car brand..",
    "Broj telefona..": "Phone number..",
    "Opis...": "Description...",
    "Koristi postojeći broj": "Use existing phone number",
    "Koristi postojeći mail": "Use existing email",
    "Objavi": "Publish",
    "Obriši oglas.": "Delete listing.",
    "Unesite naslov oglasa.": "Enter listing title.",
    "Brisanje oglasa": "Delete listing",
    "Da li ste sigurni da želite da obrišete ovaj oglas?": "Are you sure you want to delete this listing?",
    "Prijavite se da biste videli poruke.": "Log in to view messages.",
    "Nemate još nijednu poruku.": "You don't have any messages yet.",
    "Napiši poruku...": "Write a message...",
    "Admin tim": "Admin team",
    "Prijavite se da biste videli omiljene oglase.": "Log in to view favorite listings.",
    "Nemate još nijedan omiljeni oglas.": "You don't have any favorite listings yet.",
    "Omiljeno": "Favorites",
    "Prijavite se da biste videli omiljene oglase.": "Log in to view favorite listings.",
    "Prijavite se da biste videli sačuvane oglase.": "Log in to view saved listings.",
    "Nemate sačuvanih oglasa.": "You have no saved listings.",
    "Nemate sačuvanih oglasa": "You have no saved listings",
    "Nemate još nijedan omiljeni oglas.": "You don't have any favorite listings yet.",
    "Sačuvani oglasi": "Saved listings",
    "Omiljeno": "Favorites",

}

PREFIKSI = [
    ("Telefon: ", "Phone: "),
    ("Lokacija: ", "Location: "),
    ("Od: ", "From: "),
    ("Do: ", "To: "),
    ("Postavljeno: ", "Posted: "),
    ("Mail: ", "Email: "),
    ("Vreme polaska: ", "Departure time: "),
    ("Automobil: ", "Car: "),
    ("Ruta: ", "Route: "),
    ("Adresa: ", "Address: "),
    ("Opis:\n", "Description:\n"),
    ("Ocena: ", "Rating: "),
]

def prevedi_tekst(tekst: str) -> str:
    if not tekst or not isinstance(tekst, str):
        return tekst
    if tekst in TACAN_PREVOD:
        return TACAN_PREVOD[tekst]
    for sr_pref, en_pref in PREFIKSI:
        if tekst.startswith(sr_pref):
            return en_pref + tekst[len(sr_pref):]
    return tekst

def obidji_i_prevedi(kontrola):
    if kontrola is None:
        return
    if isinstance(kontrola, ft.Text):
        if kontrola.value:
            kontrola.value = prevedi_tekst(kontrola.value)
    elif isinstance(kontrola, ft.TextField):
        if kontrola.hint_text:
            kontrola.hint_text = prevedi_tekst(kontrola.hint_text)
        if kontrola.label:
            kontrola.label = prevedi_tekst(kontrola.label)
    elif isinstance(kontrola, ft.Checkbox):
        if kontrola.label:
            kontrola.label = prevedi_tekst(kontrola.label)
    elif isinstance(kontrola, ft.PopupMenuButton):
        if kontrola.tooltip:
            kontrola.tooltip = prevedi_tekst(kontrola.tooltip)
        if kontrola.items:
            for item in kontrola.items:
                obidji_i_prevedi(item)
    elif isinstance(kontrola, ft.PopupMenuItem):
        if kontrola.content:
            obidji_i_prevedi(kontrola.content)

    if hasattr(kontrola, "content") and kontrola.content is not None:
        obidji_i_prevedi(kontrola.content)
    if hasattr(kontrola, "controls") and kontrola.controls:
        for dete in kontrola.controls:
            obidji_i_prevedi(dete)
    if hasattr(kontrola, "title") and kontrola.title is not None:
        obidji_i_prevedi(kontrola.title)
    if hasattr(kontrola, "actions") and kontrola.actions:
        for akcija in kontrola.actions:
            obidji_i_prevedi(akcija)

def aktiviraj_prevodilac(page: ft.Page, stanje_aplikacije: dict):
    originalni_update = page.update

    def novi_update(*args, **kwargs):
        if stanje_aplikacije.get("jezik") == "en":
            for k in page.controls:
                obidji_i_prevedi(k)
            for s in page.services:
                obidji_i_prevedi(s)
        return originalni_update(*args, **kwargs)

    page.update = novi_update
