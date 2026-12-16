import { Link } from "@inertiajs/react";
import { Plus } from "lucide-react";
import type { Akcja } from "@/lib/typy";

const OBWODKA: Record<string, string> = { robimy: "ring-turkus", do_decyzji: "ring-zolc", zmiana: "ring-zolc" };

/** Najbliższe akcje jak relacje na górze aplikacji. Turkusowa obwódka = robimy, żółta = czeka. */
export function Kolka({ akcje }: { akcje: Akcja[] }) {
  return (
    <ul className="relacje mb-8">
      <li>
        <Link href="/akcje/nowa/" className="group flex w-20 flex-col items-center gap-2 text-center text-sm leading-tight">
          <span className="flex size-[4.5rem] items-center justify-center rounded-full border-2 border-dashed border-input group-hover:bg-card"><Plus aria-hidden="true" /></span>Nowa akcja
        </Link>
      </li>
      {akcje.map((a) => {
        const [, dzien, miesiac] = a.termin.includes("–") ? ["", a.termin.split("–")[0]!.trim().split(" ")[0]!, a.termin.split(" ").at(-1)!] : a.termin.split(" ");
        return (
          <li key={a.id}>
            <Link href={`/akcje/${a.id}/`} className="group flex w-20 flex-col items-center gap-2 text-center text-sm leading-tight">
              <span className={`flex size-[4.5rem] flex-col items-center justify-center rounded-full bg-card ring-4 ring-inset ${a.zmienione.length ? "ring-zolc" : OBWODKA[a.status]}`}>
                <span className="font-[family-name:var(--font-tytul)] text-2xl leading-none font-extrabold">{dzien}</span><span className="text-xs">{miesiac!.slice(0, 3)}</span>
              </span>
              <span className="line-clamp-2">{a.nazwa.split(":")[0]}</span><span className="sr-only">{a.status_nazwa}</span>
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
