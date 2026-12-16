export type Wspolne = {
  firma: { id: number; nazwa: string } | null;
  firmy: { id: number; nazwa: string }[];
  uzytkownik: { nazwa: string } | null;
  komunikaty: { tekst: string; poziom: string }[];
  sso: { nazwa: string } | null;
};
export type Akcja = {
  id: number; nazwa: string; termin: string; od: string; miesiac: number; status: string; status_nazwa: string;
  okazja: string | null; decyzja_do: string; po_terminie: boolean; start: string | null; cena: string; minela: boolean;
  zmienione: string[];
};
export type Publikacja = {
  id: number; data: string; dzien: string; temat: string; format: string; format_id: string; akcja: { id: number; nazwa: string } | null;
  status: string; status_nazwa: string; adres: string; zasieg: number | null; wyslania: number | null; telefony: number | null;
  na_100: number | null; spozniona: boolean; czeka_na_decyzje: boolean; brak_wynikow: boolean;
};
export type Okazja = { id: number; nazwa: string; od: string; do: string; termin: string; data_pewna: boolean; uwagi: string };
export type Decyzja = { id: number; wybor: string; nazwa: string; dopisek: string; kto: string; czas: string; z_linku: boolean };
export type Zajete = { termin: string; start: string | null; rodzaj: string; goscie: number; wstepne: boolean; data: string };
export type LinkOsoby = { osoba: string; adres: string };
export type Opcja = { id: string | number; nazwa: string };
export type Bledy = Record<string, string>;
