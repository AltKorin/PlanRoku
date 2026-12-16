import { router, useForm, usePage } from "@inertiajs/react";
import { Awatar } from "@/components/Awatar";
import { Kopiuj } from "@/components/Kopiuj";
import Layout from "@/components/Layout";
import { klasaSelect, Pole } from "@/components/Pole";
import { Potwierdz } from "@/components/Potwierdz";
import { Sekcja } from "@/components/Sekcja";
import { POLA } from "@/components/Wyniki";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import type { Bledy, Opcja, Wspolne } from "@/lib/typy";

const PUSTE = { data: "", temat: "", format: "post", akcja: "", tresc: "", status: "planowana", adres: "", zasieg: "", wyslania: "", telefony: "" };
type Wartosci = typeof PUSTE;

export default function PublikacjaFormularz({ id, wartosci, start, bledy, formaty, akcje, polecenie, ostrzezenie }: {
  id: number | null; wartosci: Wartosci | null; start: { akcja: string; data: string }; bledy: Bledy; formaty: Opcja[]; akcje: Opcja[];
  polecenie: string | null; ostrzezenie: boolean;
}) {
  const f = useForm<Wartosci>(wartosci ?? { ...PUSTE, ...start });
  const pole = (n: keyof Wartosci) => ({ name: n, value: f.data[n], onChange: (e: { target: { value: string } }) => f.setData(n, e.target.value) });
  const { firma } = usePage<Wspolne>().props;
  const opublikowana = f.data.status === "opublikowana";
  return (
    <Layout tytul={id ? "Publikacja" : "Nowa publikacja"}>
      {ostrzezenie && <p className="mb-5 max-w-3xl rounded-xl bg-zolc px-5 py-4 font-medium">Nie publikuj jeszcze. Ta akcja nie ma decyzji „robimy”, więc treść możesz przygotować, ale nie wrzucać.</p>}
      <div className="grid items-start gap-10 lg:grid-cols-[minmax(0,1fr)_20rem]">
        <div>
      {polecenie && (
        <Sekcja tytul="Napisz z pomocą AI" opis="Skopiuj polecenie, wklej do swojego czatu AI, a gotowy tekst wklej niżej i popraw po swojemu.">
          <Kopiuj tekst={polecenie} napis="Kopiuj polecenie" />
          <details className="mt-3 max-w-3xl"><summary className="cursor-pointer py-1 text-muted-foreground">Pokaż treść</summary><pre className="mt-2 rounded-xl bg-card p-5 text-sm whitespace-pre-wrap">{polecenie}</pre></details>
        </Sekcja>
      )}
      <form className="max-w-3xl space-y-5" onSubmit={(e) => { e.preventDefault(); f.post(id ? `/publikacje/${id}/` : "/publikacje/nowa/", { preserveState: true }); }}>
        <Pole etykieta="Temat" blad={bledy.temat}><Input required maxLength={200} {...pole("temat")} /></Pole>
        <div className="grid gap-4 sm:grid-cols-2">
          <Pole etykieta="Data" blad={bledy.data}><Input type="date" required {...pole("data")} /></Pole>
          <Pole etykieta="Format" blad={bledy.format}><select className={klasaSelect} {...pole("format")}>{formaty.map((o) => <option key={o.id} value={o.id}>{o.nazwa}</option>)}</select></Pole>
        </div>
        <Pole etykieta="Akcja" blad={bledy.akcja} podpowiedz="Temat stały to np. „pierogi lepione na miejscu”">
          <select className={klasaSelect} {...pole("akcja")}><option value="">Temat stały, bez akcji</option>{akcje.map((o) => <option key={o.id} value={o.id}>{o.nazwa}</option>)}</select>
        </Pole>
        <Pole etykieta="Treść" blad={bledy.tresc}><Textarea className="min-h-40" maxLength={5000} {...pole("tresc")} /></Pole>
        <label className="flex min-h-11 items-center gap-3"><input type="checkbox" name="status" checked={opublikowana}
          onChange={(e) => f.setData((d) => ({ ...d, status: e.target.checked ? "opublikowana" : "planowana", ...(e.target.checked ? {} : { zasieg: "", wyslania: "", telefony: "" }) }))} />Opublikowana</label>
        {bledy.status && <p role="alert" className="text-sm text-destructive">{bledy.status}</p>}
        {opublikowana && (
          <fieldset className="space-y-4 rounded-xl bg-card p-5">
            <legend className="px-1 font-semibold">Wyniki po tygodniu</legend>
            <div className="grid gap-4 sm:grid-cols-3">
              {POLA.map(([n, nazwa]) => <Pole key={n} etykieta={nazwa} blad={bledy[n]}><Input type="number" min={0} inputMode="numeric" {...pole(n)} /></Pole>)}
            </div>
            <Pole etykieta="Link do publikacji" blad={bledy.adres}><Input type="url" inputMode="url" placeholder="https://" maxLength={500} {...pole("adres")} /></Pole>
          </fieldset>
        )}
        <div className="flex flex-wrap gap-3">
          <Button disabled={f.processing}>Zapisz publikację</Button>
          {id && f.data.tresc && <Kopiuj tekst={f.data.tresc} napis="Kopiuj treść" wariant="outline" />}
          {id && <Potwierdz przycisk={<Button type="button" variant="outline" className="text-destructive">Usuń publikację</Button>} tytul={`Usunąć publikację „${wartosci?.temat}”?`}
            skutek="Zniknie z planu razem z treścią i wynikami. Post w mediach społecznościowych zostanie bez zmian." tak="Usuń publikację" onTak={() => router.post(`/publikacje/${id}/usun/`)} />}
        </div>
      </form>
        </div>
        <aside aria-label="Podgląd publikacji" className="overflow-hidden rounded-3xl border-[6px] border-foreground bg-card lg:sticky lg:top-8">
          <div className="flex items-center gap-3 p-3"><Awatar nazwa={firma?.nazwa ?? ""} /><p className="font-semibold">{firma?.nazwa}</p></div>
          <div data-format={f.data.format} className="okladka flex aspect-[4/5] flex-col justify-end p-5">
            <p className="font-[family-name:var(--font-tytul)] text-3xl leading-[1.05] font-extrabold [overflow-wrap:anywhere]">{f.data.temat || "Tu będzie temat"}</p>
          </div>
          <p className="max-h-60 overflow-y-auto p-4 text-[0.95rem] whitespace-pre-line [overflow-wrap:anywhere]">{f.data.tresc || <span className="text-muted-foreground">Treść zobaczysz tu w trakcie pisania.</span>}</p>
        </aside>
      </div>
    </Layout>
  );
}
