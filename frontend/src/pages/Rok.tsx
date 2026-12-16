import { Link, router } from "@inertiajs/react";
import Layout from "@/components/Layout";
import { Sekcja } from "@/components/Sekcja";
import { Status } from "@/components/Status";
import { Button } from "@/components/ui/button";
import type { Akcja, Okazja, Opcja } from "@/lib/typy";

type NaOsi = Akcja & { pasek: { od: number; akcja: number; do: number; decyzja: number | null } };
type OkazjaRoku = Okazja & { miesiac: number; akcji: number; minela: boolean };

export default function Rok({ rok, miesiace, dzis_x, akcje, okazje, zestawy }: {
  rok: number; miesiace: string[]; dzis_x: number | null; akcje: NaOsi[]; okazje: OkazjaRoku[]; zestawy: Opcja[];
}) {
  return (
    <Layout tytul={`Rok ${rok}`} akcje={<>
      <Button variant="outline" asChild><Link href={`/rok/?rok=${rok - 1}`}>{rok - 1}</Link></Button>
      <Button variant="outline" asChild><Link href={`/rok/?rok=${rok + 1}`}>{rok + 1}</Link></Button>
      <Button asChild><Link href="/akcje/nowa/">Dodaj akcję</Link></Button>
    </>}>
      {akcje.length > 0 && (
        <Sekcja tytul="Kiedy o czym mówicie" opis="Żółty pasek to czas zapowiadania, turkusowy to sama akcja, kreska to termin decyzji.">
          {/* na telefonie oś jest za wąska: te same akcje są niżej w miesiącach */}
          <div className="hidden rounded-xl bg-card p-5 md:block">
            <div className="os text-xs text-muted-foreground" aria-hidden="true">
              <span />
              <div className="grid grid-cols-12">{miesiace.map((m) => <span key={m} className="pl-1">{m.slice(0, 3).toLowerCase()}</span>)}</div>
            </div>
            <ul>
              {akcje.map((a) => (
                <li key={a.id} className="os items-center border-t">
                  <Link href={`/akcje/${a.id}/`} title={a.nazwa}
                    className={`truncate py-1.5 text-sm underline-offset-4 hover:underline ${a.status === "nie_robimy" ? "text-muted-foreground line-through" : ""}`}>
                    {a.nazwa}<span className="sr-only">, {a.termin}, {a.status_nazwa}</span>
                  </Link>
                  <div className="os-tlo relative h-8" aria-hidden="true">
                    {a.status !== "nie_robimy" && <>
                      <span className="absolute top-2.5 h-3 rounded-l-sm bg-zolc" style={{ left: `${a.pasek.od}%`, width: `${a.pasek.akcja - a.pasek.od}%` }} />
                      <span className={`absolute top-2.5 h-3 min-w-2 rounded-r-sm ${a.status === "robimy" ? "bg-turkus" : "border-2 border-foreground bg-card"}`}
                        style={{ left: `min(${a.pasek.akcja}%, calc(100% - 0.5rem))`, width: `${a.pasek.do - a.pasek.akcja}%` }} />
                      {a.pasek.decyzja !== null && a.status !== "robimy" && <span className="absolute top-1 h-6 w-0.5 bg-foreground" style={{ left: `${a.pasek.decyzja}%` }} />}
                    </>}
                    {dzis_x !== null && <span className="absolute inset-y-0 w-px bg-destructive" style={{ left: `${dzis_x}%` }} />}
                  </div>
                </li>
              ))}
            </ul>
            <p className="mt-3 text-sm text-muted-foreground">Pełny turkus: robimy. Sama ramka: czeka na decyzję.{dzis_x !== null && " Czerwona linia: dziś."}</p>
          </div>
        </Sekcja>
      )}
      <Sekcja tytul="Miesiąc po miesiącu">
        <div className="grid items-start gap-4 md:grid-cols-2 xl:grid-cols-3">
          {miesiace.map((m, i) => {
            const a = akcje.filter((x) => x.miesiac === i + 1);
            const o = okazje.filter((x) => x.miesiac === i + 1);
            return (
              <section key={m} className="rounded-xl bg-card p-5">
                <h3 className="text-2xl font-extrabold">{m}</h3>
                {!a.length && !o.length && <p className="mt-2 text-sm text-muted-foreground">Brak okazji i akcji.</p>}
                <ul className="mt-2 space-y-2">
                  {a.map((x) => (
                    <li key={x.id} className="flex items-start justify-between gap-2">
                      <span className="min-w-0"><Link href={`/akcje/${x.id}/`} className="font-medium underline-offset-4 hover:underline">{x.nazwa}</Link>
                        <span className="block text-sm text-muted-foreground">{x.termin}</span></span>
                      <Status status={x.status} nazwa={x.status_nazwa} />
                    </li>
                  ))}
                </ul>
                {o.length > 0 && (
                  <ul className="mt-3 space-y-1 border-t pt-3 text-sm">
                    {o.map((x) => (
                      <li key={x.id} className="flex flex-wrap items-baseline justify-between gap-x-3">
                        <Link href={`/okazje/${x.id}/`} className="underline-offset-4 hover:underline">
                          {x.nazwa} <span className="text-muted-foreground">{x.termin}{!x.data_pewna && " (do sprawdzenia)"}</span>
                        </Link>
                        {x.akcji === 0 && !x.minela && <Link className="font-semibold text-turkus-tekst underline" href={`/akcje/nowa/?okazja=${x.id}`} aria-label={`Zaplanuj akcję: ${x.nazwa}`}>Zaplanuj</Link>}
                      </li>
                    ))}
                  </ul>
                )}
              </section>
            );
          })}
        </div>
      </Sekcja>
      <div className="flex flex-wrap gap-3">
        <Button variant="outline" asChild><Link href="/okazje/nowa/">Dodaj okazję</Link></Button>
        {zestawy.map((z) => <Button key={z.id} variant="outline" onClick={() => router.post("/okazje/typowe/", { zestaw: z.id, rok })}>Dodaj typowe okazje na {rok}: {z.nazwa}</Button>)}
      </div>
    </Layout>
  );
}
