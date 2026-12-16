const inicjaly = (n: string) => n.split(/\s+/).filter(Boolean).slice(0, 2).map((s) => s[0]!.toUpperCase()).join("");

export const Awatar = ({ nazwa }: { nazwa: string }) => (
  <span aria-hidden="true" className="flex size-11 flex-none items-center justify-center rounded-full bg-turkus font-[family-name:var(--font-tytul)] text-lg font-extrabold">{inicjaly(nazwa)}</span>
);
