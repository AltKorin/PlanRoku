import { Head, Link, router, usePage } from "@inertiajs/react";
import { CalendarRange, LayoutGrid, LogOut, Plus, Settings, Sparkles } from "lucide-react";
import type { ReactNode } from "react";
import { Awatar } from "@/components/Awatar";
import type { Wspolne } from "@/lib/typy";
import { cn } from "@/lib/utils";

const MENU = [
  { href: "/", nazwa: "Co teraz", ikona: Sparkles, pod: [] as string[] },
  { href: "/rok/", nazwa: "Rok", ikona: CalendarRange, pod: ["/akcje/", "/okazje/"] },
  { href: "/publikacje/", nazwa: "Publikacje", ikona: LayoutGrid, pod: [] },
  { href: "/ustawienia/", nazwa: "Ustawienia", ikona: Settings, pod: [] },
];

export function Komunikaty() {
  const { komunikaty } = usePage<Wspolne>().props;
  return (
    <div role="status">
      {komunikaty.map((k, i) => (
        <p key={i} className={cn("mb-4 rounded-lg px-4 py-3 font-medium",
          k.poziom === "error" ? "bg-destructive text-white" : k.poziom === "warning" ? "bg-zolc" : "bg-turkus")}>
          {k.tekst}
        </p>
      ))}
    </div>
  );
}

export default function Layout({ children, tytul, akcje, waski = false }: { children: ReactNode; tytul: string; akcje?: ReactNode; waski?: boolean }) {
  const { props, url } = usePage<Wspolne>();
  const { firma, firmy, uzytkownik } = props;
  const aktywny = (m: (typeof MENU)[number]) =>
    (m.href === "/" ? url === "/" || url.startsWith("/?") : url.startsWith(m.href)) || m.pod.some((p) => url.startsWith(p));
  const pozycja = (m: (typeof MENU)[number]) => (
    <Link href={m.href} aria-current={aktywny(m) ? "page" : undefined}
      className={cn("flex min-h-14 flex-col items-center justify-center gap-0.5 rounded-full text-xs font-medium lg:min-h-12 lg:flex-row lg:justify-start lg:gap-3 lg:px-4 lg:text-base",
        aktywny(m) ? "font-bold lg:bg-turkus" : "text-muted-foreground hover:text-foreground lg:hover:bg-muted")}>
      <m.ikona aria-hidden="true" className={cn("size-6", aktywny(m) && "stroke-[2.6]")} />{m.nazwa}
    </Link>
  );
  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[15rem_minmax(0,1fr)]">
      <Head title={`${tytul} | Plan roku`} />
      <a href="#tresc" className="sr-only focus:not-sr-only focus:absolute focus:z-20 focus:bg-card focus:p-3">Przejdź do treści</a>

      <header className="flex items-center gap-3 px-4 pt-4 lg:sticky lg:top-0 lg:h-dvh lg:flex-col lg:items-stretch lg:gap-6 lg:bg-card lg:px-3 lg:py-6">
        <div className="flex min-w-0 flex-1 items-center gap-3 lg:flex-none lg:px-2">
          <Awatar nazwa={firma?.nazwa ?? ""} />
          <div className="min-w-0 leading-tight">
            {firmy.length > 1 ? (
              <select aria-label="Firma" className="w-full truncate bg-transparent font-semibold" value={firma?.id} onChange={(e) => router.post(`/firma/${e.target.value}/`)}>
                {firmy.map((f) => <option key={f.id} value={f.id}>{f.nazwa}</option>)}
              </select>
            ) : <span className="block truncate font-semibold">{firma?.nazwa}</span>}
            <span className="block text-sm text-muted-foreground">Plan roku</span>
          </div>
        </div>
        {/* jedna nawigacja: pasek na dole na telefonie, kolumna po lewej na komputerze */}
        <nav aria-label="Główna" className="dolny-pasek fixed inset-x-0 bottom-0 z-10 border-t bg-card lg:static lg:border-0">
          <ul className="grid grid-cols-5 items-center px-1 lg:flex lg:flex-col lg:items-stretch lg:gap-1 lg:px-0">
            <li>{pozycja(MENU[0])}</li>
            <li>{pozycja(MENU[1])}</li>
            <li className="lg:order-last lg:mt-4">
              <Link href="/publikacje/nowa/" className="mx-auto flex size-12 items-center justify-center rounded-full bg-primary text-primary-foreground hover:bg-primary/90 lg:mx-0 lg:h-12 lg:w-full lg:gap-2 lg:font-semibold">
                <Plus aria-hidden="true" className="size-6" /><span className="sr-only lg:not-sr-only">Nowa publikacja</span>
              </Link>
            </li>
            <li>{pozycja(MENU[2])}</li>
            <li>{pozycja(MENU[3])}</li>
          </ul>
        </nav>
        <button type="button" onClick={() => router.post("/wyloguj/")}
          className="flex min-h-11 items-center gap-2 rounded-full px-3 text-sm text-muted-foreground hover:text-foreground lg:mt-auto">
          <LogOut aria-hidden="true" className="size-5" /><span className="sr-only lg:not-sr-only">Wyloguj: {uzytkownik?.nazwa}</span>
        </button>
      </header>

      <main id="tresc" className={cn("mx-auto w-full px-4 pt-5 pb-28 lg:px-8 lg:py-8", waski ? "max-w-2xl" : "max-w-6xl")}>
        <Komunikaty />
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <h1 className="text-3xl font-extrabold tracking-tight lg:text-4xl">{tytul}</h1>
          {akcje && <div className="flex flex-wrap gap-2">{akcje}</div>}
        </div>
        {children}
      </main>
    </div>
  );
}
