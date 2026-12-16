import { Head, useForm, usePage } from "@inertiajs/react";
import { Komunikaty } from "@/components/Layout";
import { Pole } from "@/components/Pole";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import type { Bledy, Wspolne } from "@/lib/typy";

export default function Logowanie({ bledy }: { bledy: Bledy }) {
  const { sso } = usePage<Wspolne>().props;
  const next = new URLSearchParams(window.location.search).get("next") ?? "/";
  const f = useForm({ login: "", haslo: "" });
  const formularz = (
    <form className="space-y-4" onSubmit={(e) => { e.preventDefault(); f.post(window.location.pathname + window.location.search, { preserveState: true }); }}>
      <Pole etykieta="Login">
        <Input name="login" required autoComplete="username" spellCheck={false} autoCapitalize="none" autoCorrect="off"
          value={f.data.login} onChange={(e) => f.setData("login", e.target.value)} />
      </Pole>
      <Pole etykieta="Hasło" blad={bledy.haslo}>
        <Input name="haslo" type="password" required autoComplete="current-password" value={f.data.haslo} onChange={(e) => f.setData("haslo", e.target.value)} />
      </Pole>
      <Button className="w-full" variant={sso ? "outline" : "default"} disabled={f.processing}>Zaloguj</Button>
    </form>
  );
  return (
    <main className="flex min-h-dvh items-center justify-center bg-turkus px-4">
      <Head title="Logowanie | Plan roku" />
      <div className="w-full max-w-sm space-y-5 rounded-2xl bg-card p-7">
        <div>
          <h1 className="text-4xl font-extrabold tracking-tight">Plan roku</h1>
          <p className="text-muted-foreground">Co proponujecie ludziom, kiedy i czy to już pewne.</p>
        </div>
        <Komunikaty />
        {sso ? (
          <>
            <Button asChild className="w-full"><a href={`/oidc/login/?next=${encodeURIComponent(next)}`}>Zaloguj przez {sso.nazwa}</a></Button>
            <details open={Boolean(bledy.haslo)} className="rounded-md border p-3">
              <summary className="cursor-pointer text-sm text-muted-foreground">Logowanie awaryjne</summary>
              <div className="pt-4">{formularz}</div>
            </details>
          </>
        ) : formularz}
      </div>
    </main>
  );
}
