import { Link, router } from "@inertiajs/react";
import { useState } from "react";
import { Kopiuj } from "@/components/Kopiuj";
import Layout from "@/components/Layout";
import { klasaSelect, Pole } from "@/components/Pole";
import { Potwierdz } from "@/components/Potwierdz";
import { Siatka } from "@/components/Okladka";
import { Sekcja } from "@/components/Sekcja";
import { Status } from "@/components/Status";
import { Zajete } from "@/components/Zajete";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import type { Akcja as A, Decyzja, LinkOsoby, Publikacja, Zajete as Z } from "@/lib/typy";

const KARTA = [["godziny", "Godziny"], ["cena", "Cena"], ["co_w_cenie", "Co gość dostaje"], ["miejsca", "Liczba miejsc"], ["minimum", "Odbędzie się od ilu osób"],
  ["rezerwacje", "Rezerwacje"], ["atrakcje", "Muzyka i atrakcje"], ["odpowiada", "Kto odpowiada"], ["zdjecia", "Zdjęcia"], ["uwagi", "Notatki dla Ciebie"]] as const;

export default function Akcja({ akcja: a, decyzje, publikacje, zaplanowanych, rozpiski, linki, zajete }: {
  akcja: A & { pola: Record<string, string | number>; termin_rok: string }; decyzje: Decyzja[]; publikacje: Publikacja[]; zaplanowanych: number;
  rozpiski: { id: string; nazwa: string }[]; linki: LinkOsoby[]; zajete: Z[] | null;
}) {
  const [schemat, setSchemat] = useState(rozpiski[0].id);
  const [dopisek, setDopisek] = useState("");
  const url = `/akcje/${a.id}/`;
  const decyzja = (wybor: string) => router.post(`${url}decyzja/`, { wybor, dopisek }, { preserveScroll: true, onSuccess: () => setDopisek("") });
  const puste = KARTA.filter(([k]) => a.pola[k] === "" && !["uwagi", "zdjecia", "atrakcje", "minimum"].includes(k)).map(([, n]) => n.toLowerCase());
  return (
    <Layout tytul={a.nazwa} akcje={<>
      <Button variant="outline" asChild><Link href={`${url}edycja/`}>Zmień</Link></Button>
      <Potwierdz przycisk={<Button variant="outline" className="text-destructive">Usuń</Button>} tytul={`Usunąć akcję „${a.nazwa}”?`} tak="Usuń akcję"
        skutek={`Znikną też zaplanowane publikacje (${zaplanowanych}). Opublikowane zostaną razem z wynikami, a decyzje w historii.`} onTak={() => router.post(`${url}usun/`)} />
    </>}>
      <div className="-mt-3 mb-6 flex flex-wrap items-center gap-3">
        <Status status={a.status} nazwa={a.status_nazwa} /><span>{a.termin_rok}</span>{a.okazja && <span className="text-muted-foreground">Okazja: {a.okazja}</span>}
      </div>

      <Sekcja tytul="Decyzja">
        <div className="space-y-4 rounded-xl bg-card p-5">
          {a.zmienione.length > 0 && <p className="rounded-lg bg-zolc px-4 py-3 font-medium">Po decyzji zmieniono: {a.zmienione.join(", ")}. Poprzednia zgoda tego nie obejmuje.</p>}
          {a.status === "do_decyzji" && <p className={a.po_terminie ? "text-destructive" : ""}>{a.po_terminie ? "Termin decyzji minął: " : "Decyzja potrzebna do: "}<b>{a.decyzja_do}</b></p>}
          {(a.status === "do_decyzji" || a.zmienione.length > 0) && puste.length > 0 && <p className="text-sm text-muted-foreground">Przed wysłaniem uzupełnij, jeśli wiesz: {puste.join(", ")}.</p>}
          {(a.status === "do_decyzji" || a.zmienione.length > 0) && (
            <div className="flex flex-wrap items-center gap-3">
              {linki.length ? linki.map((l) => <Kopiuj key={l.adres} tekst={l.adres} napis={`Kopiuj link: ${l.osoba}`} />)
                : <Button asChild><Link href="/ustawienia/#linki">Utwórz link do decyzji</Link></Button>}
            </div>
          )}
          {a.status === "zmiana" && <Button onClick={() => decyzja("do_decyzji")}>Poprawione, wyślij ponownie do decyzji</Button>}
          <details className="rounded-md border px-3 py-2">
            <summary className="cursor-pointer py-1 font-medium">Wpisz decyzję z rozmowy</summary>
            <div className="space-y-3 py-3">
              <Pole etykieta="Dopisek" podpowiedz="Np. kto i kiedy to powiedział. Przy „Do zmiany” wymagany."><Input name="dopisek" maxLength={500} value={dopisek} onChange={(e) => setDopisek(e.target.value)} /></Pole>
              <div className="flex flex-wrap gap-2">
                <Button type="button" variant="outline" onClick={() => decyzja("robimy")}>Robimy</Button>
                <Button type="button" variant="outline" onClick={() => decyzja("nie_robimy")}>Nie robimy</Button>
                <Button type="button" variant="outline" onClick={() => decyzja("zmiana")}>Do zmiany</Button>
                {a.status !== "do_decyzji" && a.status !== "zmiana" && <Button type="button" variant="outline" onClick={() => decyzja("do_decyzji")}>Zapytaj ponownie</Button>}
              </div>
            </div>
          </details>
          {decyzje.length > 0 && (
            <ul className="space-y-1 text-sm">
              {decyzje.map((d) => <li key={d.id}><b>{d.nazwa}</b>{d.dopisek && `: ${d.dopisek}`} <span className="text-muted-foreground">({d.kto}{d.z_linku && ", z linku"}, {d.czas})</span></li>)}
            </ul>
          )}
        </div>
      </Sekcja>

      <Zajete lista={zajete} />

      <Sekcja tytul="Publikacje">
        {publikacje.some((p) => p.czeka_na_decyzje) && <p className="mb-3">Możesz przygotowywać treści, ale nie publikuj: akcja nie ma jeszcze decyzji „robimy”.</p>}
        {publikacje.length > 0 && <Siatka publikacje={publikacje.map((p) => ({ ...p, akcja: null }))} />}
        {a.status !== "nie_robimy" && !a.minela && (
          <div className="mt-4 flex flex-wrap items-end gap-3">
            <Pole etykieta="Rozpisz od daty wstecz" className="w-full sm:w-96">
              <select name="schemat" className={klasaSelect} value={schemat} onChange={(e) => setSchemat(e.target.value)}>
                {rozpiski.map((r) => <option key={r.id} value={r.id}>{r.nazwa}</option>)}
              </select>
            </Pole>
            <Button variant={publikacje.length ? "outline" : "default"} onClick={() => router.post(`${url}rozpisz/`, { schemat }, { preserveScroll: true })}>Dodaj publikacje</Button>
            <Button variant="outline" asChild><Link href={`/publikacje/nowa/?akcja=${a.id}`}>Dodaj jedną ręcznie</Link></Button>
          </div>
        )}
      </Sekcja>

      <Sekcja tytul="Karta akcji">
        <dl className="divide-y rounded-xl bg-card">
          {KARTA.map(([k, n]) => (
            <div key={k} className="grid gap-x-4 px-4 py-2.5 sm:grid-cols-[14rem_1fr]">
              <dt className="text-muted-foreground">{n}</dt>
              <dd className="whitespace-pre-line">{a.pola[k] === "" ? <span className="text-muted-foreground">nieustalone</span> : a.pola[k]}</dd>
            </div>
          ))}
        </dl>
      </Sekcja>
    </Layout>
  );
}
