import { useForm } from "@inertiajs/react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Pole } from "@/components/Pole";
import type { Publikacja } from "@/lib/typy";

export const POLA = [["zasieg", "Zasięg"], ["wyslania", "Wysłania i zapisania"], ["telefony", "Telefony i wiadomości"]] as const;

/** Trzy liczby przy publikacji, w miejscu, bez przechodzenia na inny ekran. */
export function Wyniki({ p, wroc }: { p: Publikacja; wroc: string }) {
  const f = useForm({ zasieg: p.zasieg ?? "", wyslania: p.wyslania ?? "", telefony: p.telefony ?? "", wroc });
  return (
    <form className="grid items-end gap-3 sm:grid-cols-3" aria-label={`Wyniki: ${p.temat}`}
      onSubmit={(e) => { e.preventDefault(); f.post(`/publikacje/${p.id}/wyniki/`, { preserveScroll: true }); }}>
      {POLA.map(([pole, nazwa]) => (
        <Pole key={pole} etykieta={nazwa}>
          <Input name={pole} type="number" min={0} step={1} inputMode="numeric" value={f.data[pole]}
            onChange={(e) => f.setData(pole, e.target.value)} />
        </Pole>
      ))}
      <Button className="sm:col-span-3 sm:justify-self-start" disabled={f.processing}>Zapisz wyniki</Button>
    </form>
  );
}
