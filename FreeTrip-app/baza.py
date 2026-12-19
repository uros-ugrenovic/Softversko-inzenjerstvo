import hashlib
import os
import mysql.connector

def hesiraj_lozinku(lozinka: str, salt: str = None) -> str:
    if salt is None:
        salt = os.urandom(16).hex()
    hes = hashlib.sha256((salt + lozinka).encode("utf-8")).hexdigest()
    return f"{salt}${hes}"

def proveri_lozinku(unesena_lozinka: str, sacuvani_hes: str) -> bool:
    if "$" not in sacuvani_hes:
        return unesena_lozinka == sacuvani_hes
    salt, _ = sacuvani_hes.split("$", 1)
    return hesiraj_lozinku(unesena_lozinka, salt) == sacuvani_hes

def povezi_se():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="freetrip"
    )

def dohvati_oglase(trenutni_korisnik_id=None):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    if trenutni_korisnik_id:
        upit = """
            SELECT o.*, CONCAT(k.ime, ' ', k.prezime) AS autor,
            (SELECT COUNT(*) FROM omiljeno om WHERE om.oglas_id = o.id AND om.korisnik_id = %s) > 0 AS omiljeno
            FROM oglasi o
            JOIN korisnici k ON o.korisnik_id = k.id
            ORDER BY o.id DESC
        """
        kursor.execute(upit, (trenutni_korisnik_id,))
    else:
        upit = """
            SELECT o.*, CONCAT(k.ime, ' ', k.prezime) AS autor, 0 AS omiljeno
            FROM oglasi o
            JOIN korisnici k ON o.korisnik_id = k.id
            ORDER BY o.id DESC
        """
        kursor.execute(upit)
    rezultat = kursor.fetchall()
    kursor.close()
    konekcija.close()
    return rezultat

def promeni_omiljeno_u_bazi(oglas_id, trenutni_korisnik_id):
    if not trenutni_korisnik_id:
        return False
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("SELECT korisnik_id FROM oglasi WHERE id = %s", (oglas_id,))
    vlasnik = kursor.fetchone()
    if not vlasnik or vlasnik[0] == trenutni_korisnik_id:
        kursor.close()
        konekcija.close()
        return False
    kursor.execute("SELECT id FROM omiljeno WHERE oglas_id = %s AND korisnik_id = %s", (oglas_id, trenutni_korisnik_id))
    postoji = kursor.fetchone()
    if postoji:
        kursor.execute("DELETE FROM omiljeno WHERE oglas_id = %s AND korisnik_id = %s", (oglas_id, trenutni_korisnik_id))
        novi_status = False
    else:
        kursor.execute("INSERT INTO omiljeno (korisnik_id, oglas_id) VALUES (%s, %s)", (trenutni_korisnik_id, oglas_id))
        novi_status = True
    konekcija.commit()
    kursor.close()
    konekcija.close()
    return novi_status

def prijavi_korisnika(email, lozinka):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    kursor.execute("SELECT * FROM korisnici WHERE email = %s", (email,))
    korisnik = kursor.fetchone()
    kursor.close()
    konekcija.close()
    if korisnik and proveri_lozinku(lozinka, korisnik["lozinka"]):
        return korisnik
    return None

def registruj_korisnika(ime, prezime, telefon, email, lozinka):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    zasticena_lozinka = hesiraj_lozinku(lozinka)
    try:
        kursor.execute(
            "INSERT INTO korisnici (ime, prezime, telefon, email, lozinka) VALUES (%s, %s, %s, %s, %s)",
            (ime, prezime, telefon, email, zasticena_lozinka)
        )
        konekcija.commit()
        novi_id = kursor.lastrowid
        kursor.execute("SELECT * FROM korisnici WHERE id = %s", (novi_id,))
        korisnik = kursor.fetchone()
        return True, korisnik
    except mysql.connector.IntegrityError:
        return False, "Korisnik sa ovim e-mailom već postoji."
    finally:
        kursor.close()
        konekcija.close()

def promeni_lozinku_u_bazi(korisnik_id, trenutna_lozinka, nova_lozinka):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("SELECT lozinka FROM korisnici WHERE id=%s", (korisnik_id,))
    red = kursor.fetchone()
    if not red or not proveri_lozinku(trenutna_lozinka, red[0]):
        kursor.close()
        konekcija.close()
        return False, "Trenutna lozinka nije tačna."
    nova_zasticena = hesiraj_lozinku(nova_lozinka)
    kursor.execute("UPDATE korisnici SET lozinka=%s WHERE id=%s", (nova_zasticena, korisnik_id))
    konekcija.commit()
    kursor.close()
    konekcija.close()
    return True, "Lozinka je uspešno promenjena."

def dohvati_moje_oglase(korisnik_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    upit = """
        SELECT o.*,
        (SELECT COUNT(*) FROM omiljeno om WHERE om.oglas_id = o.id) AS broj_lajkova
        FROM oglasi o
        WHERE o.korisnik_id = %s
        ORDER BY o.id DESC
    """
    kursor.execute(upit, (korisnik_id,))
    rezultat = kursor.fetchall()
    kursor.close()
    konekcija.close()
    return rezultat

def azuriraj_profil(korisnik_id, ime, prezime, lokacija, telefon, email, slika=None):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    try:
        kursor.execute(
            "UPDATE korisnici SET ime=%s, prezime=%s, lokacija=%s, telefon=%s, email=%s, slika=%s WHERE id=%s",
            (ime, prezime, lokacija, telefon, email, slika, korisnik_id)
        )
        konekcija.commit()
        kursor.execute("SELECT * FROM korisnici WHERE id=%s", (korisnik_id,))
        return True, kursor.fetchone()
    except mysql.connector.IntegrityError:
        return False, "Ovaj e-mail je već zauzet."
    finally:
        kursor.close()
        konekcija.close()

def obrisi_profil_u_bazi(korisnik_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("DELETE FROM korisnici WHERE id=%s", (korisnik_id,))
    konekcija.commit()
    kursor.close()
    konekcija.close()
def sacuvaj_prijavu_problema(korisnik_id, opis):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    kursor.execute("INSERT INTO prijave_problema (korisnik_id, opis) VALUES (%s, %s)", (korisnik_id, opis))
    upit_admin = """
        SELECT k.id,
        (SELECT COUNT(DISTINCT IF(p.posiljalac_id = k.id, p.primalac_id, p.posiljalac_id))
         FROM poruke p WHERE p.posiljalac_id = k.id OR p.primalac_id = k.id) AS broj_razgovora
        FROM korisnici k
        WHERE k.uloga = 'admin' AND k.id != %s
        ORDER BY broj_razgovora ASC, k.id ASC
        LIMIT 1
    """
    kursor.execute(upit_admin, (korisnik_id,))
    izabrani_admin = kursor.fetchone()
    if izabrani_admin:
        poruka_tekst = f"[PRIJAVA PROBLEMA]: {opis}"
        kursor.execute(
            "INSERT INTO poruke (posiljalac_id, primalac_id, tekst) VALUES (%s, %s, %s)",
            (korisnik_id, izabrani_admin["id"], poruka_tekst)
        )
    konekcija.commit()
    kursor.close()
    konekcija.close()

def dodaj_oglas(korisnik_id, tip, naslov, adresa, od_mesto, do_mesto, vreme_polaska, marka_auta, telefon, email, opis, datum, slika=None):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    upit = """
        INSERT INTO oglasi (korisnik_id, tip, naslov, adresa, od_mesto, do_mesto, vreme_polaska, marka_auta, telefon, email, opis, datum_postavljanja, slika)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    kursor.execute(upit, (korisnik_id, tip, naslov, adresa, od_mesto, do_mesto, vreme_polaska, marka_auta, telefon, email, opis, datum, slika))
    konekcija.commit()
    kursor.close()
    konekcija.close()

def izmeni_oglas(oglas_id, naslov, adresa, od_mesto, do_mesto, vreme_polaska, marka_auta, telefon, email, opis, slika=None):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    upit = """
        UPDATE oglasi SET naslov=%s, adresa=%s, od_mesto=%s, do_mesto=%s, vreme_polaska=%s, marka_auta=%s, telefon=%s, email=%s, opis=%s, slika=%s
        WHERE id=%s
    """
    kursor.execute(upit, (naslov, adresa, od_mesto, do_mesto, vreme_polaska, marka_auta, telefon, email, opis, slika, oglas_id))
    konekcija.commit()
    kursor.close()
    konekcija.close()

def obrisi_oglas(oglas_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("DELETE FROM oglasi WHERE id=%s", (oglas_id,))
    konekcija.commit()
    kursor.close()
    konekcija.close()

def dohvati_oglas_po_id(oglas_id, trenutni_korisnik_id=None):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    if trenutni_korisnik_id:
        upit = """
            SELECT o.*, CONCAT(k.ime, ' ', k.prezime) AS autor, k.slika AS autor_slika,
            (SELECT COUNT(*) FROM omiljeno om WHERE om.oglas_id = o.id AND om.korisnik_id = %s) > 0 AS omiljeno
            FROM oglasi o
            JOIN korisnici k ON o.korisnik_id = k.id
            WHERE o.id = %s
        """
        kursor.execute(upit, (trenutni_korisnik_id, oglas_id))
    else:
        upit = """
            SELECT o.*, CONCAT(k.ime, ' ', k.prezime) AS autor, k.slika AS autor_slika, 0 AS omiljeno
            FROM oglasi o
            JOIN korisnici k ON o.korisnik_id = k.id
            WHERE o.id = %s
        """
        kursor.execute(upit, (oglas_id,))
    rezultat = kursor.fetchone()
    kursor.close()
    konekcija.close()
    return rezultat

def dohvati_recenzije(oglas_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    upit = """
        SELECT r.*, CONCAT(k.ime, ' ', k.prezime) AS autor, k.slika AS autor_slika,
        COALESCE((SELECT MAX(r2.ocena) FROM recenzije r2 WHERE r2.oglas_id = r.oglas_id AND r2.korisnik_id = r.korisnik_id AND r2.ocena > 0), 0) AS ocena_korisnika
        FROM recenzije r
        JOIN korisnici k ON r.korisnik_id = k.id
        WHERE r.oglas_id = %s AND r.komentar != ''
        ORDER BY r.id DESC
    """
    kursor.execute(upit, (oglas_id,))
    rezultat = kursor.fetchall()
    kursor.close()
    konekcija.close()
    return rezultat

def dohvati_statistiku_ocena(oglas_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("SELECT COUNT(*), AVG(ocena) FROM recenzije WHERE oglas_id = %s AND ocena > 0", (oglas_id,))
    red = kursor.fetchone()
    kursor.close()
    konekcija.close()
    broj = red[0] if red and red[0] else 0
    prosek = round(float(red[1]), 1) if red and red[1] else 0.0
    return prosek, broj

def korisnik_vec_ocenio(oglas_id, korisnik_id):
    if not korisnik_id:
        return False
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("SELECT id FROM recenzije WHERE oglas_id = %s AND korisnik_id = %s AND ocena > 0", (oglas_id, korisnik_id))
    postoji = kursor.fetchone() is not None
    kursor.close()
    konekcija.close()
    return postoji

def oceni_oglas_u_bazi(oglas_id, korisnik_id, ocena, datum):
    if not korisnik_id or korisnik_vec_ocenio(oglas_id, korisnik_id):
        return
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("SELECT korisnik_id FROM oglasi WHERE id = %s", (oglas_id,))
    vlasnik = kursor.fetchone()
    if not vlasnik or vlasnik[0] == korisnik_id:
        kursor.close()
        konekcija.close()
        return
    kursor.execute(
        "INSERT INTO recenzije (oglas_id, korisnik_id, ocena, komentar, datum) VALUES (%s, %s, %s, '', %s)",
        (oglas_id, korisnik_id, ocena, datum)
    )
    konekcija.commit()
    kursor.close()
    konekcija.close()

def dodaj_recenziju(oglas_id, korisnik_id, ocena, komentar, datum):
    if not korisnik_id:
        return
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("SELECT korisnik_id FROM oglasi WHERE id = %s", (oglas_id,))
    vlasnik = kursor.fetchone()
    if not vlasnik or vlasnik[0] == korisnik_id:
        kursor.close()
        konekcija.close()
        return
    kursor.execute(
        "INSERT INTO recenzije (oglas_id, korisnik_id, ocena, komentar, datum) VALUES (%s, %s, 0, %s, %s)",
        (oglas_id, korisnik_id, komentar, datum)
    )
    konekcija.commit()
    kursor.close()
    konekcija.close()

def obrisi_recenziju(recenzija_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("DELETE FROM recenzije WHERE id = %s", (recenzija_id,))
    konekcija.commit()
    kursor.close()
    konekcija.close()

def dohvati_druge_admine(moj_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    kursor.execute(
        "SELECT id, CONCAT(ime, ' ', prezime) AS ime_prezime, slika FROM korisnici WHERE uloga = 'admin' AND id != %s",
        (moj_id,)
    )
    rezultat = kursor.fetchall()
    kursor.close()
    konekcija.close()
    return rezultat

def dohvati_razgovore(moj_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    upit = """
        SELECT 
            k.id AS sagovornik_id,
            CONCAT(k.ime, ' ', k.prezime) AS sagovornik_ime,
            k.slika AS sagovornik_slika,
            k.uloga AS sagovornik_uloga,
            p.tekst AS poslednja_poruka,
            DATE_FORMAT(p.vreme, '%H:%i') AS vreme_poruke,
            (
                SELECT COUNT(*) 
                FROM poruke p2 
                WHERE p2.posiljalac_id = k.id 
                  AND p2.primalac_id = %s 
                  AND p2.procitano = 0
            ) AS neprocitano
        FROM korisnici k
        JOIN poruke p ON p.id = (
            SELECT MAX(id) 
            FROM poruke 
            WHERE (posiljalac_id = %s AND primalac_id = k.id)
               OR (posiljalac_id = k.id AND primalac_id = %s)
        )
        WHERE k.id != %s
          AND (
              k.uloga != 'admin'
              OR EXISTS (
                  SELECT 1 FROM poruke p3
                  WHERE p3.posiljalac_id = k.id AND p3.primalac_id = %s
              )
          )
        ORDER BY p.id DESC
    """
    kursor.execute(upit, (moj_id, moj_id, moj_id, moj_id, moj_id))
    razgovori = kursor.fetchall()
    kursor.close()
    konekcija.close()
    return razgovori

def dohvati_poruke_sa_korisnikom(moj_id, sagovornik_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    kursor.execute(
        "UPDATE poruke SET procitano = 1 WHERE posiljalac_id = %s AND primalac_id = %s AND procitano = 0",
        (sagovornik_id, moj_id)
    )
    konekcija.commit()
    upit = """
        SELECT *, DATE_FORMAT(vreme, '%H:%i') AS satnica
        FROM poruke
        WHERE (posiljalac_id = %s AND primalac_id = %s)
           OR (posiljalac_id = %s AND primalac_id = %s)
        ORDER BY id ASC
    """
    kursor.execute(upit, (moj_id, sagovornik_id, sagovornik_id, moj_id))
    rezultat = kursor.fetchall()
    kursor.close()
    konekcija.close()
    return rezultat

def posalji_poruku(posiljalac_id, primalac_id, tekst, slika=None):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute(
        "INSERT INTO poruke (posiljalac_id, primalac_id, tekst, slika, procitano) VALUES (%s, %s, %s, %s, 0)",
        (posiljalac_id, primalac_id, tekst, slika)
    )
    konekcija.commit()
    kursor.close()
    konekcija.close()

def prebroj_neprocitane_poruke(moj_id):
    if not moj_id:
        return 0
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    kursor.execute("SELECT COUNT(*) FROM poruke WHERE primalac_id = %s AND procitano = 0", (moj_id,))
    rez = kursor.fetchone()
    kursor.close()
    konekcija.close()
    return rez[0] if rez else 0

def dohvati_zadnju_neprocitanu_poruku(moj_id):
    if not moj_id:
        return None
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    upit = """
        SELECT p.id, p.posiljalac_id, p.tekst, CONCAT(k.ime, ' ', k.prezime) AS posiljalac_ime, k.slika AS posiljalac_slika
        FROM poruke p
        JOIN korisnici k ON k.id = p.posiljalac_id
        WHERE p.primalac_id = %s AND p.procitano = 0
        ORDER BY p.id DESC
        LIMIT 1
    """
    kursor.execute(upit, (moj_id,))
    rez = kursor.fetchone()
    kursor.close()
    konekcija.close()
    return rez

def dohvati_korisnika_po_id(korisnik_id):
    konekcija = povezi_se()
    kursor = konekcija.cursor(dictionary=True, buffered=True)
    kursor.execute("SELECT * FROM korisnici WHERE id = %s", (korisnik_id,))
    korisnik = kursor.fetchone()
    kursor.close()
    konekcija.close()
    return korisnik

def admin_resetuj_lozinku(korisnik_id, nova_lozinka):
    konekcija = povezi_se()
    kursor = konekcija.cursor(buffered=True)
    novi_hes = hesiraj_lozinku(nova_lozinka)
    kursor.execute("UPDATE korisnici SET lozinka = %s WHERE id = %s", (novi_hes, korisnik_id))
    konekcija.commit()
    kursor.close()
    konekcija.close()
