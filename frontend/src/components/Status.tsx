import { Badge } from "@/components/ui/badge";

const STYL: Record<string, string> = {
  do_decyzji: "border-transparent bg-zolc text-foreground",
  zmiana: "border-transparent bg-zolc text-foreground",
  robimy: "border-transparent bg-turkus text-foreground",
  nie_robimy: "border-input text-muted-foreground",
  planowana: "border-input text-foreground",
  opublikowana: "border-transparent bg-turkus text-foreground",
};

export const Status = ({ status, nazwa }: { status: string; nazwa: string }) =>
  <Badge variant="outline" className={`px-2.5 py-1 font-semibold ${STYL[status]}`}>{nazwa}</Badge>;
