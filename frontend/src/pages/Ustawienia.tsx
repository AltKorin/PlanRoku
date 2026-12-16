import { router, useForm } from "@inertiajs/react";
import { useState } from "react";
import { Kopiuj } from "@/components/Kopiuj";
import Layout from "@/components/Layout";
import { Pole } from "@/components/Pole";
import { Potwierdz } from "@/components/Potwierdz";
import { Lista, Sekcja } from "@/components/Sekcja";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import type { Bledy } from "@/lib/typy";

type L = { id: number; osoba: string; aktywny: boolean; adres: string | null; utworzono: string; decyzji: number };

function LinkWiersz({ l }: { l: L }) {
  const [osoba, setOsoba] = useState(l.osoba);
  const zapisz = (d: object) => router.post(`/linki/${l.id}/`, { osoba, ...d }, { preserveScroll: true });
  return (
    <li className="space-y-3 px-4 py-3">
      <p><b>{l.osoba}</b> <span className="text-sm text-muted-foreground">utworzony {l.utworzono}, decyzji: {l.decyzji}{!l.aktywny && ", wyłączony"}</span></p>
      <div className="flex flex-wrap items-center gap-3">
        {l.adres && <Kopiuj tekst={l.adres} napis="Kopiuj link" />}
        <Button variant="outline" onClick={() => zapisz({ aktywny: !l.aktywny })}>{l.aktywny ? "Wyłącz link" : "Włącz link"}</Button>
        <Potwierdz przycisk={<Button variant="outline" className="text-destructive">Usuń</Button>} tytul={`Usunąć link: ${l.osoba}?`} tak="Usuń link"
          skutek="Adres przestanie działać na zawsze. Podjęte decyzje zostaną w historii." onTak={() => router.post(`/linki/${l.id}/usun/`, {}, { preserveScroll: true })} />
      </div>
      <form className="flex flex-wrap items-end gap-3" onSubmit={(e) => { e.preventDefault(); zapisz({}); }}>
        <Pole etykieta="Dla kogo" className="w-56"><Input name="osoba" required maxLength={80} value={osoba} onChange={(e) => setOsoba(e.target.value)} /></Pole>
        <Button variant="outline" disabled={osoba === l.osoba}>Zmień nazwę</Button>
      </form>
    </li>
  );
}

export default function Ustawienia({ wartosci, bledy, email, linki }: {
  wartosci: { nazwa: string; opis: string; kontakt: string; co_mamy: string; przypomnienia: boolean }; bledy: Bledy; email: string; linki: L[];
}) {
  const f = useForm(wartosci);
  const nowy = useForm({ osoba: "" });
  return (
    <Layout tytul="Ustawienia">
      <Sekcja tytul="O firmie" opis="Te informacje trafiają do poleceń dla AI, żeby nie zmyślało.">
        <form className="max-w-2xl space-y-5" onSubmit={(e) => { e.preventDefault(); f.post("/ustawienia/", { preserveState: true }); }}>
          <Pole etykieta="Nazwa" blad={bledy.nazwa}><Input name="nazwa" required maxLength={120} value={f.data.nazwa} onChange={(e) => f.setData("nazwa", e.target.value)} /></Pole>
          <Pole etykieta="Czym się zajmujecie i gdzie" blad={bledy.opis}><Input name="opis" maxLength={300} value={f.data.opis} onChange={(e) => f.setData("opis", e.target.value)} /></Pole>
          <Pole etykieta="Telefon i adres do postów" blad={bledy.kontakt}><Input name="kontakt" maxLength={200} value={f.data.kontakt} onChange={(e) => f.setData("kontakt", e.target.value)} /></Pole>
          <Pole etykieta="Co naprawdę macie" blad={bledy.co_mamy} podpowiedz="Np. sala na 60 osób, parking, menu bezglutenowe, pierogi lepione rano"><Textarea name="co_mamy" maxLength={3000} value={f.data.co_mamy} onChange={(e) => f.setData("co_mamy", e.target.value)} /></Pole>
          <label className="flex min-h-11 items-center gap-3"><input type="checkbox" name="przypomnienia" checked={f.data.przypomnienia} onChange={(e) => f.setData("przypomnienia", e.target.checked)} />
            <span>W poniedziałek rano wyślij mi mail z tym, co czeka{email ? ` (${email})` : " (Twoje konto nie ma jeszcze adresu e-mail)"}</span></label>
          <Button disabled={f.processing}>Zapisz ustawienia</Button>
        </form>
      </Sekcja>
      <div id="linki" className="scroll-mt-4">
        <Sekcja tytul="Linki do decyzji" opis="Osoba z linkiem widzi akcje czekające na decyzję i odpowiada bez zakładania konta. Każdy, kto ma ten adres, może zdecydować, więc wysyłaj go tylko jednej osobie.">
          {linki.length > 0 && <Lista>{linki.map((l) => <LinkWiersz key={`${l.id}-${l.osoba}`} l={l} />)}</Lista>}
          <form className="mt-4 flex flex-wrap items-end gap-3" onSubmit={(e) => { e.preventDefault(); nowy.post("/linki/nowy/", { preserveScroll: true, onSuccess: () => nowy.reset() }); }}>
            <Pole etykieta="Nowy link dla" podpowiedz="Np. Anna, właścicielka" className="w-64"><Input name="osoba" required maxLength={80} value={nowy.data.osoba} onChange={(e) => nowy.setData("osoba", e.target.value)} /></Pole>
            <Button className="mb-6.5" disabled={nowy.processing}>Utwórz link</Button>
          </form>
        </Sekcja>
      </div>
    </Layout>
  );
}
