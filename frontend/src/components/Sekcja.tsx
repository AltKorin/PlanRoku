import type { ReactNode } from "react";

export const Sekcja = ({ tytul, opis, children }: { tytul: string; opis?: string; children: ReactNode }) => (
  <section className="mb-10">
    <h2 className="text-xl font-bold">{tytul}</h2>
    {opis && <p className="mt-0.5 max-w-prose text-muted-foreground">{opis}</p>}
    <div className="mt-3">{children}</div>
  </section>
);

export const Lista = ({ children }: { children: ReactNode }) =>
  <ul className="divide-y overflow-hidden rounded-xl bg-card">{children}</ul>;
