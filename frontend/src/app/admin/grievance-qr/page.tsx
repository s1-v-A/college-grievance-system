"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertCircle, ArrowLeft, Download, Loader2, Printer } from "lucide-react";
import { QRCodeSVG } from "qrcode.react";

import { getGlobalGrievanceUrl } from "@/lib/api";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function AdminGrievanceQrPage() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getGlobalGrievanceUrl()
      .then(setUrl)
      .catch((cause) =>
        setError(cause instanceof Error ? cause.message : "Could not load the grievance URL."),
      )
      .finally(() => setLoading(false));
  }, []);

  function downloadQr() {
    const svg = document.getElementById("global-grievance-qr");
    if (!(svg instanceof SVGSVGElement)) {
      setError("The QR code is not ready to download.");
      return;
    }

    const svgFile = new Blob([new XMLSerializer().serializeToString(svg)], {
      type: "image/svg+xml;charset=utf-8",
    });
    const downloadUrl = URL.createObjectURL(svgFile);
    const anchor = document.createElement("a");
    anchor.href = downloadUrl;
    anchor.download = "college-grievance-qr.svg";
    anchor.click();
    window.setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
  }

  return (
    <div className="space-y-6">
      <div className="print:hidden">
        <Button asChild variant="ghost" size="sm">
          <Link href="/admin">
            <ArrowLeft />
            Back to dashboard
          </Link>
        </Button>
        <h1 className="mt-3 text-2xl font-semibold">Global grievance QR</h1>
        <p className="text-sm text-muted-foreground">
          This reusable QR opens the public form, where submitters choose a department.
        </p>
      </div>

      {error && (
        <Alert variant="destructive" className="print:hidden">
          <AlertCircle />
          <AlertTitle>Grievance QR unavailable</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <Card
        id="global-grievance-qr-print"
        className="mx-auto max-w-xl print:border-0 print:shadow-none"
      >
        <CardHeader className="items-center text-center">
          <CardTitle>Submit a College Grievance</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col items-center gap-5">
          {loading ? (
            <div className="flex items-center gap-2 py-12 text-muted-foreground">
              <Loader2 className="animate-spin" />
              Loading QR code...
            </div>
          ) : url ? (
            <>
              <QRCodeSVG
                id="global-grievance-qr"
                value={url}
                size={280}
                level="H"
                title="Global college grievance form QR code"
              />
              <a
                href={url}
                target="_blank"
                rel="noreferrer"
                className="break-all text-center text-sm text-primary underline"
              >
                {url}
              </a>
            </>
          ) : null}
          <div className="flex flex-wrap justify-center gap-3 print:hidden">
            <Button onClick={downloadQr} disabled={loading || !url}>
              <Download />
              Download QR
            </Button>
            <Button
              variant="outline"
              onClick={() => window.print()}
              disabled={loading || !url}
            >
              <Printer />
              Print QR
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
