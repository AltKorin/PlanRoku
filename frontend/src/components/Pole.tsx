import { cloneElement, useId, type ReactElement } from "react";
import { cn } from "@/lib/utils";

/** Etykieta, pole, podpowiedź i błąd powiązane dla czytników ekranu. Dziecko = jedno pole formularza. */
export function Pole({ etykieta, blad, podpowiedz, children, className }: {
  etykieta: string; blad?: string; podpowiedz?: string; children: ReactElement<Record<string, unknown>>; className?: string;
}) {
  const id = useId();
  const opis = blad || podpowiedz ? `${id}-opis` : undefined;
  return (
    <div className={cn("space-y-1.5", className)}>
      <label htmlFor={id} className="block text-sm font-medium">
        {etykieta}{Boolean(children.props.required) && <span className="text-muted-foreground"> (wymagane)</span>}
      </label>
      {cloneElement(children, { id, "aria-describedby": opis, "aria-invalid": blad ? true : undefined })}
      {blad ? <p id={opis} role="alert" className="text-sm text-destructive">{blad}</p>
        : podpowiedz && <p id={opis} className="text-sm text-muted-foreground">{podpowiedz}</p>}
    </div>
  );
}

export const klasaSelect =
  "h-9 w-full rounded-md border border-input bg-card px-3 shadow-xs focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50";
