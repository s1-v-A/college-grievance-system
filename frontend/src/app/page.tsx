import Link from "next/link";
import { ArrowRight, SearchCheck, Send } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function Home() {
  return (
    <main className="flex-1 bg-muted/30">
      <section className="mx-auto max-w-6xl px-4 py-16 md:py-24">
        <div className="max-w-3xl">
          <p className="mb-3 text-sm font-semibold text-primary">
            College support and grievance portal
          </p>
          <h1 className="text-4xl font-semibold tracking-tight md:text-5xl">
            Share a concern. Receive a clear response.
          </h1>
          <p className="mt-5 max-w-2xl text-lg text-muted-foreground">
            Students and teachers can submit grievances to the appropriate
            department and track progress using a public ticket reference.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Button asChild size="lg">
              <Link href="/grievance">
                Submit a grievance
                <ArrowRight />
              </Link>
            </Button>
            <Button asChild size="lg" variant="outline">
              <Link href="/track">
                <SearchCheck />
                Track a ticket
              </Link>
            </Button>
          </div>
        </div>

        <div className="mt-12 grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <Send className="mb-2 size-5 text-primary" />
              <CardTitle>Submit a grievance</CardTitle>
              <CardDescription>
                Choose a department, provide your concern, and receive a ticket
                reference when submitted.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button asChild variant="link" className="px-0">
                <Link href="/grievance">Open grievance form</Link>
              </Button>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <SearchCheck className="mb-2 size-5 text-primary" />
              <CardTitle>Track progress</CardTitle>
              <CardDescription>
                Enter your ticket number to view the current status and
                permitted response history.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button asChild variant="link" className="px-0">
                <Link href="/track">Track a ticket</Link>
              </Button>
            </CardContent>
          </Card>
        </div>
      </section>
    </main>
  );
}
