class Komento:
    def __init__(self, sovelluslogiikka):
        self._sovelluslogiikka = sovelluslogiikka
        self._edellinen_arvo = sovelluslogiikka.arvo()

    def suorita(self):
        raise NotImplementedError

    def kumoa(self):
        self._sovelluslogiikka.aseta_arvo(self._edellinen_arvo)


class Summa(Komento):
    def __init__(self, sovelluslogiikka, arvo):
        super().__init__(sovelluslogiikka)
        self._arvo = arvo

    def suorita(self):
        self._edellinen_arvo = self._sovelluslogiikka.arvo()
        self._sovelluslogiikka.plus(self._arvo)


class Erotus(Komento):
    def __init__(self, sovelluslogiikka, arvo):
        super().__init__(sovelluslogiikka)
        self._arvo = arvo

    def suorita(self):
        self._edellinen_arvo = self._sovelluslogiikka.arvo()
        self._sovelluslogiikka.miinus(self._arvo)


class Nollaus(Komento):
    def suorita(self):
        self._edellinen_arvo = self._sovelluslogiikka.arvo()
        self._sovelluslogiikka.nollaa()
