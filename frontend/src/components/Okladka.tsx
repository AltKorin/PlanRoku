import { Link } from "@inertiajs/react";
import { CircleCheck, Film, GalleryHorizontal, Image, Shapes, Timer, type LucideIcon } from "lucide-react";
import type { Publikacja } from "@/lib/typy";

export const IKONA: Record<string, LucideIcon> = { post: Image, relacja: Timer, rolka: Film, karuzela: GalleryHorizontal, grafika: Shapes };
export const liczba = (n: number | null) => n === null ? "–" : n.toLocaleString("pl-PL");

/** Okładka w siatce miesiąca: data, temat, format. Opublikowana pokazuje wyniki. */
export function Okladka({ p }: { p: Publikacja }) {
  const Ikona = IKONA[p.format_id] ?? Image;
  const [dzien, numer, miesiac] = p.dzien.split(" ");
  return (
    <li>
      <Link href={`/publikacje/${p.id}/`} data-format={p.format_id} data-czeka={p.czeka_na_decyzje}
        className="okladka flex aspect-[4/5] flex-col rounded-lg p-3 transition-transform hover:-translate-y-0.5 focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-ring sm:p-4">
        <span className="flex items-start justify-between gap-2">
          <span className="leading-none"><span className="block font-[family-name:var(--font-tytul)] text-4xl font-extrabold">{numer}</span><span className="mt-1 block text-sm">{miesiac}, {dzien}</span></span>
          <span><Ikona aria-hidden="true" className="size-6" /><span className="sr-only">{p.format}</span></span>
        </span>
        <span className="mt-auto line-clamp-4 font-[family-name:var(--font-tytul)] text-lg leading-tight font-bold">{p.temat}</span>
        {p.akcja && <span className="mt-1 truncate text-sm">{p.akcja.nazwa}</span>}
        <span className="mt-2 text-sm font-semibold">
          {p.status === "opublikowana" ? <span className="flex items-center gap-1"><CircleCheck aria-hidden="true" className="size-4 flex-none" />{p.brak_wynikow ? "Wpisz wyniki" : `${liczba(p.zasieg)} zobaczyło`}</span>
            : p.czeka_na_decyzje ? "Czeka na decyzję" : p.spozniona ? "Termin minął" : "Zaplanowana"}
        </span>
      </Link>
    </li>
  );
}

export const Siatka = ({ publikacje }: { publikacje: Publikacja[] }) =>
  <ul className="grid grid-cols-2 gap-2 sm:grid-cols-3 sm:gap-3 xl:grid-cols-4">{publikacje.map((p) => <Okladka key={p.id} p={p} />)}</ul>;
