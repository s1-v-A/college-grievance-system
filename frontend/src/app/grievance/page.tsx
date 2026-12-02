import { GrievanceForm } from "@/components/grievance-form";

export default function GrievancePage() {
  return (
    <main className="flex-1 bg-muted/30">
      <div className="mx-auto max-w-3xl px-4 py-10">
        <GrievanceForm />
      </div>
    </main>
  );
}
