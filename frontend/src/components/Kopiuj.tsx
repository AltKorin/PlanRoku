import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";

/** Kopiowanie z potwierdzeniem dla oka i czytnika ekranu. Gdy przeglądarka odmówi, mówimy to wprost. */
export function Kopiuj({ tekst, napis, wariant = "default" }: { tekst: string; napis: string; wariant?: "default" | "outline" }) {
  const [stan, setStan] = useState("");
  const zegar = useRef<number>(undefined);
  const kopiuj = async () => {
    window.clearTimeout(zegar.current);
    try {
      await navigator.clipboard.writeText(tekst);
      setStan("Skopiowane");
    } catch {
      setStan("Nie udało się. Zaznacz tekst i skopiuj ręcznie.");
    }
    zegar.current = window.setTimeout(() => setStan(""), 4000);
  };
  return (
    <span className="inline-flex flex-wrap items-center gap-2">
      <Button type="button" variant={wariant} onClick={kopiuj}>{napis}</Button>
      <span role="status" className="text-sm font-semibold text-turkus-tekst">{stan}</span>
    </span>
  );
}
