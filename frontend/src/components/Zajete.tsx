import type { Zajete as Z } from "@/lib/typy";

export function Zajete({ lista }: { lista: Z[] | null }) {
  if (!lista) return null;
  return (
    <aside className="mb-6 rounded-xl bg-card px-4 py-3">
      <h2 className="font-semibold">Zajęte w Kalendarzu przyjęć</h2>
      {lista.length === 0 ? <p className="text-muted-foreground">W tym czasie nie ma żadnego przyjęcia.</p> : (
        <ul className="mt-1 text-sm">
          {lista.map((z, i) => <li key={i}>{z.termin}{z.start && `, ${z.start}`}: {z.rodzaj}{z.goscie > 0 && `, ${z.goscie} os.`}{z.wstepne && " (wstępnie)"}</li>)}
        </ul>
      )}
    </aside>
  );
}
