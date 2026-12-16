import { Head, router } from "@inertiajs/react";
import { Check, MessageSquare, X } from "lucide-react";
import { useState } from "react";
import { Awatar } from "@/components/Awatar";
import { Komunikaty } from "@/components/Layout";
import { Pole } from "@/components/Pole";
import { Status } from "@/components/Status";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import type { Akcja, Decyzja } from "@/lib/typy";

type Karta = Akcja & { ustalenia: { nazwa: string; wartosc: string }[]; decyzja: Decyzja | null };

const Ustalenia = ({ a }: { a: Karta }) => a.ustalenia.length ? (
  <dl className="space-y-1.5 text-lg">
    {a.ustalenia.map((u) => <div key={u.nazwa}><dt className="inline font-semibold">{u.nazwa}: </dt><dd className="inline whitespace-pre-line">{u.wartosc}</dd></div>)}
  </dl>
) : <p className="text-lg">Szczegóły nie są jeszcze ustalone. Wybierz „Zmieńmy”, żeby je dopisać.</p>;

/** Trzy odpowiedzi; „Zmieńmy” otwiera pole na dopisek. */
function Odpowiedz({ a, poZapisie }: { a: Karta; poZapisie: () => void }) {
  const [uwagi, setUwagi] = useState(false);
  const [dopisek, setDopisek] = useState("");
  const [wysylam, setWysylam] = useState(false);
  const wyslij = (wybor: string) => router.post(window.location.pathname, { akcja: a.id, wybor, dopisek: wybor === "zmiana" ? dopisek : "" },
    { onStart: () => setWysylam(true), onFinish: () => setWysylam(false), onSuccess: poZapisie });
  if (uwagi) {
    return (
      <form className="space-y-3 rounded-2xl bg-card p-4 text-foreground" onSubmit={(e) => { e.preventDefault(); wyslij("zmiana"); }}>
        <Pole etykieta="Co zmienić?" podpowiedz="Np. „cena 99 zł, tylko do 18:00”"><Textarea name="dopisek" required maxLength={500} autoFocus value={dopisek} onChange={(e) => setDopisek(e.target.value)} /></Pole>
        <div className="flex gap-2"><Button className="h-12 flex-1 text-base" disabled={wysylam}>Wyślij</Button><Button type="button" className="h-12 text-base" variant="outline" onClick={() => setUwagi(false)}>Wróć</Button></div>
      </form>
    );
  }
  return (
    <div className="grid gap-2">
      <Button className="h-14 text-lg" disabled={wysylam} onClick={() => wyslij("robimy")}><Check aria-hidden="true" className="size-6" />Robimy</Button>
      <div className="grid grid-cols-2 gap-2">
        <Button className="h-14 text-base" variant="outline" disabled={wysylam} onClick={() => setUwagi(true)}><MessageSquare aria-hidden="true" className="size-5" />Zmieńmy</Button>
        <Button className="h-14 text-base" variant="outline" disabled={wysylam} onClick={() => wyslij("nie_robimy")}><X aria-hidden="true" className="size-5" />Nie robimy</Button>
      </div>
    </div>
  );
}

/** Decyzja już podjęta (można zmienić) albo taka, która ma jeszcze czas. */
function Wiersz({ a, gotowa, poZapisie }: { a: Karta; gotowa: boolean; poZapisie: () => void }) {
  return (
    <li className="rounded-xl bg-card p-4">
      <div className="flex items-start justify-between gap-3"><h3 className="text-lg leading-tight font-bold">{a.nazwa}</h3>{gotowa && <Status status={a.status} nazwa={a.status_nazwa} />}</div>
      <p className="text-muted-foreground">{a.termin}</p>
      {a.decyzja?.dopisek && <p className="mt-1">„{a.decyzja.dopisek}”</p>}
      <details className="mt-2"><summary className="cursor-pointer py-2 font-semibold text-turkus-tekst">{gotowa ? "Zmień decyzję" : "Zdecyduj już teraz"}</summary>
        <div className="space-y-4 pt-2"><Ustalenia a={a} /><Odpowiedz a={a} poZapisie={poZapisie} /></div></details>
    </li>
  );
}

export default function Decyzje({ link, czekaja, pozniej, gotowe }: { link: { osoba: string; firma: string } | null; czekaja: Karta[]; pozniej: Karta[]; gotowe: Karta[] }) {
  const [zrobione, setZrobione] = useState(0);
  const [pominiete, setPominiete] = useState(0);
  if (!link) {
    return (
      <main className="mx-auto min-h-dvh max-w-xl px-5 py-10">
        <Head title="Decyzje | Plan roku" />
        <h1 className="text-3xl font-extrabold">Ten link już nie działa</h1><p className="mt-2 text-lg">Poproś o nowy osobę, która go wysłała.</p>
      </main>
    );
  }
  const a = czekaja.length ? czekaja[pominiete % czekaja.length] : undefined;
  if (a) {
    const ile = zrobione + czekaja.length;
    const teraz = zrobione + (pominiete % czekaja.length);
    return (
      <main className={`min-h-dvh ${a.zmienione.length ? "bg-zolc" : "bg-turkus"}`}>
        <Head title="Decyzje | Plan roku" />
        <div className="mx-auto flex min-h-dvh max-w-md flex-col px-5 pt-4 pb-[max(1.25rem,env(safe-area-inset-bottom))]">
          <div className="flex gap-1" role="img" aria-label={`Decyzja ${teraz + 1} z ${ile}`}>
            {Array.from({ length: ile }, (_, i) => <span key={i} className={`h-1.5 flex-1 rounded-full ${i <= teraz ? "bg-foreground" : "bg-foreground/25"}`} />)}
          </div>
          <div className="mt-4 mb-5 flex items-center gap-3 [&>span:first-child]:bg-card"><Awatar nazwa={link.firma} /><p className="leading-tight"><b>{link.firma}</b><br />{link.osoba}, zdecyduj o {teraz + 1}. z {ile}</p></div>
          <Komunikaty />
          <article key={a.id} className="wjazd flex flex-1 flex-col justify-center py-6">
            <p className="text-lg font-semibold">{a.termin}</p>
            <h1 className="mt-2 text-5xl leading-[0.98] font-extrabold tracking-tight [overflow-wrap:anywhere]">{a.nazwa}</h1>
            <div className="mt-6"><Ustalenia a={a} /></div>
            {a.zmienione.length > 0 ? <p className="mt-5 text-lg font-semibold">Od ostatniej zgody zmieniło się: {a.zmienione.join(", ")}. Potwierdź jeszcze raz.</p>
              : <p className="mt-5 font-medium">{a.po_terminie ? `Odpowiedź była potrzebna do: ${a.decyzja_do}` : `Odpowiedź potrzebna do: ${a.decyzja_do}`}</p>}
          </article>
          <Odpowiedz key={`o${a.id}`} a={a} poZapisie={() => setZrobione((n) => n + 1)} />
          {czekaja.length > 1 && <button type="button" className="mt-2 min-h-11 font-semibold underline underline-offset-4" onClick={() => setPominiete((n) => n + 1)}>Pomiń na razie</button>}
        </div>
      </main>
    );
  }
  return (
    <main className="mx-auto min-h-dvh max-w-md px-5 py-8">
      <Head title="Decyzje | Plan roku" />
      <Komunikaty />
      <h1 className="text-4xl leading-none font-extrabold tracking-tight">Na teraz wszystko zdecydowane</h1>
      <p className="mt-3 text-lg">Dziękujemy. Ten link zostaje ten sam, następne pytania też będą tutaj.</p>
      {gotowe.length > 0 && <><h2 className="mt-8 mb-3 text-xl font-bold">Twoje ostatnie decyzje</h2><ul className="space-y-3">{gotowe.map((g) => <Wiersz key={`${g.id}-${g.decyzja?.id}`} a={g} gotowa poZapisie={() => undefined} />)}</ul></>}
      {pozniej.length > 0 && <details className="mt-8"><summary className="cursor-pointer py-2 text-xl font-bold">Na później: {pozniej.length}</summary><ul className="mt-2 space-y-3">{pozniej.map((g) => <Wiersz key={g.id} a={g} gotowa={false} poZapisie={() => undefined} />)}</ul></details>}
    </main>
  );
}
