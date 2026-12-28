import Link from "next/link";
import { AppHeader } from "@/components/app-header";
import { AuthGate } from "@/components/auth-gate";
import { GameReport } from "./game-report";

export default function GameReportPage() {
  return (
    <AuthGate adminOnly>
      <div className="flex min-h-svh flex-col">
        <AppHeader />
        <main className="mx-auto w-full max-w-5xl flex-1 px-4 pt-8 pb-16 md:px-10">
          <Link href="/admin" className="text-sm underline underline-offset-4">
            ← Admin으로 돌아가기
          </Link>
          <GameReport />
        </main>
      </div>
    </AuthGate>
  );
}
