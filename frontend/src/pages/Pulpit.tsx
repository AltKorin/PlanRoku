import { Link, router } from "@inertiajs/react";
import { AkcjaWiersz } from "@/components/AkcjaWiersz";
import { Kopiuj } from "@/components/Kopiuj";
import Layout from "@/components/Layout";
import { Kolka } from "@/components/Kolka";
import { PostKarta } from "@/components/PostKarta";
import { Lista, Sekcja } from "@/components/Sekcja";
import { Button } from "@/components/ui/button";
import type { Akcja, LinkOsoby, Opcja, Publikacja } from "@/lib/typy";

export default function Pulpit({ dzis, decyzje, publikacje, wyniki, nadchodza, nastepna, linki, pusto, rok_planu, zestawy }: {
  dzis: string; decyzje: Akcja[]; publikacje: Publikacja[]; wyniki: Publikacja[]; nadchodza: Akcja[]; nastepna: Akcja | null; linki: LinkOsoby[];
  pusto: boolean; rok_planu: number; zestawy: Opcja[];
}) {
  if (pusto) {
    return (
      <Layout tytul="Zacznij od dat" waski>
        <p className="mb-4 max-w-prose">Plan jest pusty. Dodaj typowe okazje na {rok_planu} rok, a potem usuń te, które was nie dotyczą.</p>
        <div className="flex flex-wrap gap-3">
          {zestawy.map((z) => (
            <Button key={z.id} onClick={() => router.post("/okazje/typowe/", { zestaw: z.id, rok: rok_planu })}>Dodaj okazje: {z.nazwa}</Button>
          ))}
          <Button variant="outline" asChild><Link href="/okazje/nowa/">Dodaj własną okazję</Link></Button>
        </div>
      </Layout>
    );
  }
  const nic = !decyzje.length && !publikacje.length && !wyniki.length;
  const czekaja = decyzje.some((a) => a.status === "do_decyzji" || a.zmienione.length > 0);
  return (
    <Layout tytul="Co teraz" waski>
      <p className="-mt-4 mb-5 text-muted-foreground">{dzis}</p>
      <Kolka akcje={nadchodza} />
      {nic && <p className="mb-8 rounded-xl bg-card p-5 text-lg">{nastepna
        ? <>Dziś nic pilnego. Następna decyzja: <Link className="font-semibold underline" href={`/akcje/${nastepna.id}/`}>{nastepna.nazwa}</Link>, do {nastepna.decyzja_do}.</>
        : <>Nic nie czeka. Zajrzyj do <Link className="underline" href="/rok/">roku</Link> i zaplanuj następną akcję.</>}</p>}
      {decyzje.length > 0 && (
        <Sekcja tytul="Do ustalenia" opis="O akcji piszesz dopiero wtedy, gdy wiadomo, że się odbędzie.">
          <Lista>{decyzje.map((a) => <AkcjaWiersz key={a.id} a={a} />)}</Lista>
          {czekaja && (
            <div className="mt-3 flex flex-wrap items-center gap-3">
              {linki.length ? linki.map((l) => <Kopiuj key={l.adres} tekst={l.adres} wariant="outline" napis={`Kopiuj link: ${l.osoba}`} />)
                : <p>Chcesz, żeby ktoś potwierdził to z telefonu? <Link className="underline" href="/ustawienia/#linki">Utwórz link do decyzji</Link>.</p>}
            </div>
          )}
        </Sekcja>
      )}
      {publikacje.length > 0 && (
        <Sekcja tytul="Do wrzucenia w tym tygodniu">
          <ul className="space-y-5">{publikacje.map((p) => <PostKarta key={p.id} p={p} />)}</ul>
        </Sekcja>
      )}
      {wyniki.length > 0 && (
        <Sekcja tytul="Wpisz wyniki" opis="Minął tydzień, więc liczby już się ustabilizowały.">
          <ul className="space-y-5">{wyniki.map((p) => <PostKarta key={p.id} p={p} />)}</ul>
        </Sekcja>
      )}
      {!publikacje.length && (
        <Sekcja tytul="W tym tygodniu nic do wrzucenia">
          <p className="mb-3">Dobry moment na temat stały: kulisy kuchni, ludzie z zespołu, danie tygodnia.</p>
          <Button asChild><Link href="/publikacje/nowa/">Zaplanuj publikację</Link></Button>
        </Sekcja>
      )}
    </Layout>
  );
}
