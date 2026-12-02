import { Loader2 } from "lucide-react";

export default function Loading() {
  return (
    <main className="flex min-h-[60vh] items-center justify-center gap-2 text-muted-foreground">
      <Loader2 className="animate-spin" />
      Loading...
    </main>
  );
}
