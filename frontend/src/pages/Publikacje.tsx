import { Link } from "@inertiajs/react";
import { Kopiuj } from "@/components/Kopiuj";
import Layout from "@/components/Layout";
import { liczba, Siatka } from "@/components/Okladka";
import { Sekcja } from "@/components/Sekcja";
import { Zajete } from "@/components/Zajete";
import { Button } from "@/components/ui/button";
import type { Publikacja, Zajete as Z } from "@/lib/typy";

export default function Publikacje({ miesiac, publikacje, polecenie, zajete }: {
  miesiac: { nazwa: string; klucz: string; poprzedni: string; nastepny: string }; publikacje: Publikacja[]; polecenie: string | null; zajete: Z[] | null;
}) {
  const zWynikami = publikacje.filter((p) => p.status === "opublikowana" && !p.brak_wynikow)
    .sort((a, b) => (b.telefony ?? 0) - (a.telefony ?? 0) || (b.na_100 ?? 0) - (a.na_100 ?? 0));
  return (
    <Layout tytul={miesiac.nazwa} akcje={<>
      <Button variant="outline" asChild><Link href={`/publikacje/?m=${miesiac.poprzedni}`}>Poprzedni miesiąc</Link></Button>
      <Button variant="outline" asChild><Link href={`/publikacje/?m=${miesiac.nastepny}`}>Następny miesiąc</Link></Button>
      <Button asChild className="hidden lg:inline-flex"><Link href={`/publikacje/nowa/?data=${miesiac.klucz}-01`}>Dodaj publikację</Link></Button>
    </>}>
      <Zajete lista={zajete} />
      <Sekcja tytul={publikacje.length ? `Zaplanowane i wrzucone: ${publikacje.length}` : "Pusty miesiąc"}>
        {publikacje.length ? <Siatka publikacje={publikacje} />
          : <p className="text-muted-foreground">Nic nie zaplanowano. Otwórz akcję i rozpisz publikacje albo dodaj temat stały.</p>}
      </Sekcja>
      {zWynikami.length > 1 && (
        <Sekcja tytul="Co zadziałało" opis="Najpierw telefony i wiadomości, potem wysłania i zapisania na 100 osób. Dwa pierwsze tematy powtórz, najsłabszy odpuść.">
          <div className="overflow-x-auto rounded-xl bg-card" tabIndex={0} role="region" aria-label="Wyniki miesiąca">
            <table className="w-full text-left">
              <thead className="text-sm text-muted-foreground"><tr>{["Temat", "Telefony", "Na 100 osób", "Zasięg"].map((n, i) => <th key={n} scope="col" className={`px-4 py-2 font-medium ${i ? "text-right" : ""}`}>{n}</th>)}</tr></thead>
              <tbody>{zWynikami.map((p) => (
                <tr key={p.id} className="border-t tabular-nums"><th scope="row" className="px-4 py-2 font-medium">{p.temat}</th>
                  <td className="px-4 py-2 text-right">{p.telefony}</td><td className="px-4 py-2 text-right">{p.na_100 === null ? "–" : String(p.na_100).replace(".", ",")}</td><td className="px-4 py-2 text-right">{liczba(p.zasieg)}</td></tr>
              ))}</tbody>
            </table>
          </div>
        </Sekcja>
      )}
      {polecenie && (
        <Sekcja tytul="Zaplanuj następny miesiąc z AI" opis="Skopiuj polecenie i wklej je do swojego czatu AI. Są w nim wyniki tego miesiąca i potwierdzone terminy.">
          <Kopiuj tekst={polecenie} napis="Kopiuj polecenie" />
          <details className="mt-3"><summary className="cursor-pointer py-1 text-muted-foreground">Pokaż treść</summary><pre className="mt-2 rounded-xl bg-card p-4 text-sm whitespace-pre-wrap">{polecenie}</pre></details>
        </Sekcja>
      )}
    </Layout>
  );
}
