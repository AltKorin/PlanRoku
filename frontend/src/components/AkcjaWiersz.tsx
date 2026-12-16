import { Link } from "@inertiajs/react";
import { Status } from "@/components/Status";
import type { Akcja } from "@/lib/typy";

export function AkcjaWiersz({ a }: { a: Akcja }) {
  return (
    <li className="flex flex-wrap items-center gap-x-4 gap-y-1 px-4 py-3">
      <span className="w-32 text-muted-foreground">{a.termin}</span>
      <div className="min-w-0 flex-1 basis-56">
        <Link href={`/akcje/${a.id}/`} className="font-semibold underline-offset-4 hover:underline">{a.nazwa}</Link>
        {a.zmienione.length > 0 ? <p className="text-sm font-medium">Po decyzji zmieniono: {a.zmienione.join(", ")}. Poproś o potwierdzenie.</p>
          : a.status === "zmiana" ? <p className="text-sm font-medium">Popraw kartę i wyślij ponownie do decyzji.</p>
            : a.status === "do_decyzji" && <p className={a.po_terminie ? "text-sm text-destructive" : "text-sm text-muted-foreground"}>
              {a.po_terminie ? `Termin decyzji minął (${a.decyzja_do}). Ustal teraz albo odpuść.` : `Decyzja do: ${a.decyzja_do}`}</p>}
      </div>
      <Status status={a.status} nazwa={a.status_nazwa} />
    </li>
  );
}
