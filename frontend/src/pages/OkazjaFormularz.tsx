import { Link, router, useForm } from "@inertiajs/react";
import Layout from "@/components/Layout";
import { Pole } from "@/components/Pole";
import { Potwierdz } from "@/components/Potwierdz";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import type { Bledy, Okazja } from "@/lib/typy";

export default function OkazjaFormularz({ okazja, bledy, akcji }: { okazja: Okazja | null; bledy: Bledy; akcji: number }) {
  const f = useForm({ nazwa: okazja?.nazwa ?? "", od: okazja?.od ?? "", do: okazja?.do ?? "", data_pewna: okazja?.data_pewna ?? true, uwagi: okazja?.uwagi ?? "" });
  return (
    <Layout tytul={okazja ? okazja.nazwa : "Nowa okazja"}>
      <p className="-mt-3 mb-5 max-w-prose text-muted-foreground">Okazja to data, która i tak nadejdzie: święto, ferie, dożynki. To, co z niej zrobicie, dodajesz osobno jako akcję.</p>
      <form className="max-w-xl space-y-5" onSubmit={(e) => { e.preventDefault(); f.post(okazja ? `/okazje/${okazja.id}/` : "/okazje/nowa/", { preserveState: true }); }}>
        <Pole etykieta="Nazwa" blad={bledy.nazwa}><Input name="nazwa" required maxLength={120} value={f.data.nazwa} onChange={(e) => f.setData("nazwa", e.target.value)} /></Pole>
        <div className="grid gap-4 sm:grid-cols-2">
          <Pole etykieta="Od" blad={bledy.od}><Input name="od" type="date" required value={f.data.od} onChange={(e) => f.setData("od", e.target.value)} /></Pole>
          <Pole etykieta="Do" blad={bledy.do} podpowiedz="Puste, gdy trwa jeden dzień"><Input name="do" type="date" value={f.data.do} onChange={(e) => f.setData("do", e.target.value)} /></Pole>
        </div>
        <label className="flex min-h-11 items-center gap-3"><input type="checkbox" name="data_pewna" checked={f.data.data_pewna} onChange={(e) => f.setData("data_pewna", e.target.checked)} />Data jest pewna</label>
        <Pole etykieta="Uwagi" blad={bledy.uwagi}><Input name="uwagi" maxLength={300} value={f.data.uwagi} onChange={(e) => f.setData("uwagi", e.target.value)} /></Pole>
        <div className="flex flex-wrap gap-3">
          <Button disabled={f.processing}>Zapisz okazję</Button>
          {okazja && <Button type="button" variant="outline" asChild><Link href={`/akcje/nowa/?okazja=${okazja.id}`}>Zaplanuj akcję</Link></Button>}
          {okazja && <Potwierdz przycisk={<Button type="button" variant="outline" className="text-destructive">Usuń okazję</Button>} tytul={`Usunąć okazję „${okazja.nazwa}”?`}
            skutek={akcji ? `Liczba akcji, które stracą powiązanie z tą okazją: ${akcji}. Same akcje zostaną w planie.` : "Ta okazja nie ma żadnych akcji."} tak="Usuń okazję"
            onTak={() => router.post(`/okazje/${okazja.id}/usun/`)} />}
        </div>
      </form>
    </Layout>
  );
}
