import { Link, useForm } from "@inertiajs/react";
import Layout from "@/components/Layout";
import { klasaSelect, Pole } from "@/components/Pole";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import type { Bledy, Opcja } from "@/lib/typy";

const PUSTE = { nazwa: "", okazja: "", od: "", do: "", termin_decyzji: "", start_publikacji: "", godziny: "", cena: "", co_w_cenie: "", miejsca: "",
  minimum: "", rezerwacje: "", atrakcje: "", odpowiada: "", zdjecia: "", uwagi: "" };
type Wartosci = typeof PUSTE;

export default function AkcjaFormularz({ id, wartosci, bledy, okazje, dni_decyzji }: {
  id: number | null; wartosci: Wartosci | null; bledy: Bledy; okazje: Opcja[]; dni_decyzji: number;
}) {
  const f = useForm<Wartosci>(wartosci ?? PUSTE);
  const pole = (n: keyof Wartosci) => ({ name: n, value: f.data[n], onChange: (e: { target: { value: string } }) => f.setData(n, e.target.value) });
  return (
    <Layout tytul={id ? `Zmień: ${wartosci?.nazwa}` : "Nowa akcja"}>
      <form className="max-w-3xl space-y-8" onSubmit={(e) => { e.preventDefault(); f.post(id ? `/akcje/${id}/edycja/` : "/akcje/nowa/", { preserveState: true }); }}>
        <div className="space-y-5">
          <Pole etykieta="Co proponujecie" blad={bledy.nazwa} podpowiedz="Np. „Dzień Matki: obiad z deserem”"><Input required maxLength={160} {...pole("nazwa")} /></Pole>
          <Pole etykieta="Z jakiej okazji" blad={bledy.okazja}>
            <select className={klasaSelect} {...pole("okazja")}><option value="">Bez okazji</option>{okazje.map((o) => <option key={o.id} value={o.id}>{o.nazwa}</option>)}</select>
          </Pole>
          <div className="grid gap-4 sm:grid-cols-2">
            <Pole etykieta="Od" blad={bledy.od}><Input type="date" required {...pole("od")} /></Pole>
            <Pole etykieta="Do" blad={bledy.do} podpowiedz="Puste, gdy trwa jeden dzień"><Input type="date" {...pole("do")} /></Pole>
            <Pole etykieta="Decyzja do" blad={bledy.termin_decyzji} podpowiedz={`Puste = ${dni_decyzji} dni przed akcją`}><Input type="date" {...pole("termin_decyzji")} /></Pole>
            <Pole etykieta="Start publikacji" blad={bledy.start_publikacji} podpowiedz="Święto z obiadem: około 3 tygodnie wcześniej"><Input type="date" {...pole("start_publikacji")} /></Pole>
          </div>
        </div>
        <fieldset className="space-y-5">
          <legend className="text-lg font-bold">Karta akcji</legend>
          <p className="!mt-1 text-muted-foreground">Wpisz tylko to, co już wiadomo. Z tych pól powstaje treść pierwszego posta.</p>
          <div className="grid gap-4 sm:grid-cols-2">
            <Pole etykieta="Godziny" blad={bledy.godziny}><Input maxLength={80} {...pole("godziny")} /></Pole>
            <Pole etykieta="Cena" blad={bledy.cena} podpowiedz="Np. „120 zł od osoby, dzieci 60 zł”"><Input maxLength={120} {...pole("cena")} /></Pole>
            <Pole etykieta="Liczba miejsc" blad={bledy.miejsca}><Input type="number" min={0} inputMode="numeric" {...pole("miejsca")} /></Pole>
            <Pole etykieta="Odbędzie się od ilu osób" blad={bledy.minimum}><Input type="number" min={0} inputMode="numeric" {...pole("minimum")} /></Pole>
          </div>
          <Pole etykieta="Co gość dostaje" blad={bledy.co_w_cenie}><Textarea maxLength={1000} {...pole("co_w_cenie")} /></Pole>
          <Pole etykieta="Rezerwacje" blad={bledy.rezerwacje} podpowiedz="Telefon, do kiedy, zadatek, odwołanie"><Input maxLength={300} {...pole("rezerwacje")} /></Pole>
          <Pole etykieta="Muzyka i atrakcje" blad={bledy.atrakcje} podpowiedz="Tylko te już zamówione"><Input maxLength={300} {...pole("atrakcje")} /></Pole>
          <div className="grid gap-4 sm:grid-cols-2">
            <Pole etykieta="Kto odpowiada na miejscu" blad={bledy.odpowiada}><Input maxLength={120} {...pole("odpowiada")} /></Pole>
            <Pole etykieta="Zdjęcia: co mamy, co zrobić" blad={bledy.zdjecia}><Input maxLength={300} {...pole("zdjecia")} /></Pole>
          </div>
          <Pole etykieta="Notatki dla Ciebie" blad={bledy.uwagi} podpowiedz="Nie widać ich pod linkiem do decyzji"><Textarea maxLength={2000} {...pole("uwagi")} /></Pole>
        </fieldset>
        <div className="flex flex-wrap gap-3">
          <Button disabled={f.processing}>Zapisz akcję</Button>
          <Button type="button" variant="outline" asChild><Link href={id ? `/akcje/${id}/` : "/rok/"}>Anuluj</Link></Button>
        </div>
      </form>
    </Layout>
  );
}
