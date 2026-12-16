import { Link, router, usePage } from "@inertiajs/react";
import { Awatar } from "@/components/Awatar";
import { Wyniki } from "@/components/Wyniki";
import { Button } from "@/components/ui/button";
import type { Publikacja, Wspolne } from "@/lib/typy";

/** Publikacja na pulpicie: wygląda jak post, który zaraz wrzucisz. */
export function PostKarta({ p }: { p: Publikacja }) {
  const { firma } = usePage<Wspolne>().props;
  return (
    <li className="overflow-hidden rounded-xl bg-card">
      <div className="flex items-center gap-3 p-4">
        <Awatar nazwa={firma?.nazwa ?? ""} />
        <div className="min-w-0 flex-1 leading-tight">
          <p className="font-semibold">{firma?.nazwa}</p>
          <p className={p.spozniona ? "text-sm font-semibold text-destructive" : "text-sm text-muted-foreground"}>{p.spozniona ? `Termin minął: ${p.dzien}` : p.dzien}, {p.format.toLowerCase()}</p>
        </div>
        <Button variant="outline" size="sm" asChild><Link href={`/publikacje/${p.id}/`}>Otwórz</Link></Button>
      </div>
      <div data-format={p.format_id} data-czeka={p.czeka_na_decyzje} className="okladka flex min-h-44 flex-col justify-end p-5">
        <h3 className="max-w-md text-3xl leading-[1.05] font-extrabold">{p.temat}</h3>
        {p.akcja && <Link href={`/akcje/${p.akcja.id}/`} className="mt-2 underline underline-offset-4">{p.akcja.nazwa}</Link>}
      </div>
      <div className="p-4">
        {p.status === "opublikowana" ? <Wyniki p={p} wroc="/" />
          : p.czeka_na_decyzje ? <p className="font-medium">Jeszcze nie wrzucaj. Ta akcja nie ma decyzji „robimy”.</p>
            : <Button onClick={() => router.post(`/publikacje/${p.id}/opublikowana/`, { wroc: "/" }, { preserveScroll: true })}>Wrzucone, oznacz jako opublikowane</Button>}
      </div>
    </li>
  );
}
