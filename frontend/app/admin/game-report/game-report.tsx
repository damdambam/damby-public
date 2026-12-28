"use client";

import { useEffect, useState, type ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import { AgentSprite } from "@/src/features/agent-office/components/AgentSprite";
import { AGENTS } from "@/src/features/agent-office/data/agents";

// Claude Duet이 개발할 때마다 같은 주소에 최신 게임을 다시 올립니다. 관리자의 claude.ai 계정으로만 열립니다.
const GAME_URL = "https://claude.ai/artifact/LUmCUiHRQ49Wws5yRrpnJQ";
const UNKNOWN = "확인 불가";
const GAMER = AGENTS.find(({ id }) => id === "gamer");

// 백엔드 GameReportResponse 응답 구조
interface GameCommit {
  sha: string;
  title: string;
  details: string[];
  author: string;
  committed_at: string;
  url: string;
}

interface GameIssue {
  number: number;
  title: string;
  is_open: boolean;
  is_pull_request: boolean;
  updated_at: string;
  url: string;
}

interface GameReportData {
  period_start: string;
  period_end: string;
  commits: GameCommit[];
  changed_issues: GameIssue[];
  open_issues: GameIssue[];
  next_tasks: string[] | null;
  recent_commits: GameCommit[];
}

const TIME_FORMAT = new Intl.DateTimeFormat("ko-KR", {
  timeZone: "Asia/Seoul",
  month: "long",
  day: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
});

const formatTime = (value: string) => TIME_FORMAT.format(new Date(value));

export function GameReport() {
  const [report, setReport] = useState<GameReportData | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api<GameReportData>("/admin/game-report")
      .then((loaded) => {
        if (active) setReport(loaded);
      })
      .catch((reason: unknown) => {
        if (active) setError(reason instanceof Error ? reason.message : "개발 보고를 불러오지 못했습니다.");
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <>
      <h1 className="mt-4 text-3xl">Game Progress Report</h1>
      <p className="mt-2 text-sm text-muted-foreground">
        {report
          ? `지난밤 개발 보고 · ${formatTime(report.period_start)} ~ ${formatTime(report.period_end)}`
          : "Claude Duet이 만드는 게임의 지난밤 개발 보고입니다."}
      </p>

      <section className="pixel-box mt-6 flex flex-wrap items-center gap-4 p-5">
        {GAMER && (
          <span aria-hidden="true" className="block shrink-0 [--s:1]">
            <AgentSprite entity={GAMER} />
          </span>
        )}
        <div className="min-w-0 flex-1">
          <h2 className="text-lg font-semibold">사주 카페 경영기</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            가장 최근에 올라온 게임이 새 탭에서 열립니다. 관리자의 Claude 계정으로 로그인되어 있어야 합니다.
          </p>
        </div>
        <Button
          size="lg"
          nativeButton={false}
          render={<a href={GAME_URL} target="_blank" rel="noopener noreferrer" />}
        >
          ▶ 게임 실행
        </Button>
      </section>

      {error && <p role="alert" className="mt-6 text-sm text-destructive">{error}</p>}
      {!report && !error && <p className="mt-6 text-sm text-muted-foreground">개발 기록을 불러오는 중입니다.</p>}
      {report && <ReportSections report={report} />}
    </>
  );
}

function ReportSections({ report }: { report: GameReportData }) {
  const { commits, changed_issues, open_issues, next_tasks, recent_commits } = report;
  const changed = commits.length > 0 || changed_issues.length > 0;

  return (
    <>
      <div className="mt-6 grid gap-6 md:grid-cols-2">
        <ReportSection title="되는 것">
          {commits.length > 0 ? (
            <ItemList items={commits.flatMap(({ title, details }) => (details.length > 0 ? details : [title]))} />
          ) : (
            <p>{changed ? "새 커밋 없음" : "변경 없음"}</p>
          )}
        </ReportSection>
        <ReportSection title="안 되는 것">
          {open_issues.length > 0 ? <IssueList issues={open_issues} /> : <p>{UNKNOWN} (등록된 이슈가 없습니다)</p>}
        </ReportSection>
        <ReportSection title="다음 할 일">
          {next_tasks ? <ItemList items={next_tasks} /> : <p>{UNKNOWN}</p>}
        </ReportSection>
        <ReportSection title="근거">
          {changed ? (
            <>
              <CommitList commits={commits} />
              <IssueList issues={changed_issues} />
            </>
          ) : (
            <p>변경 없음</p>
          )}
        </ReportSection>
      </div>
      <ReportSection title="토큰 사용량" className="mt-6">
        <p>{UNKNOWN} (GitHub 기록에는 토큰 사용량이 남지 않습니다)</p>
      </ReportSection>
      <ReportSection title="최근 7일 커밋" className="mt-6">
        {recent_commits.length > 0 ? <CommitList commits={recent_commits} /> : <p>변경 없음</p>}
      </ReportSection>
    </>
  );
}

function ReportSection({ title, className = "", children }: { title: string; className?: string; children: ReactNode }) {
  return (
    <section className={`pixel-box min-w-0 p-5 text-sm leading-6 break-words ${className}`}>
      <h2 className="mb-3 text-lg font-semibold">{title}</h2>
      {children}
    </section>
  );
}

function ItemList({ items }: { items: string[] }) {
  return (
    <ul className="grid list-disc gap-1 pl-5">
      {items.map((item, index) => (
        <li key={index}>{item}</li>
      ))}
    </ul>
  );
}

function CommitList({ commits }: { commits: GameCommit[] }) {
  return (
    <ul className="grid gap-2">
      {commits.map(({ sha, title, author, committed_at, url }) => (
        <li key={sha}>
          <ExternalLink href={url}>{title}</ExternalLink>
          <span className="block text-xs text-muted-foreground">
            {sha} · {author} · {formatTime(committed_at)}
          </span>
        </li>
      ))}
    </ul>
  );
}

function IssueList({ issues }: { issues: GameIssue[] }) {
  return (
    <ul className="mt-2 grid gap-2 first:mt-0">
      {issues.map(({ number, title, is_open, is_pull_request, updated_at, url }) => (
        <li key={number}>
          <ExternalLink href={url}>{title}</ExternalLink>
          <span className="block text-xs text-muted-foreground">
            {is_pull_request ? "PR" : "이슈"} #{number} · {is_open ? "열림" : "닫힘"} · {formatTime(updated_at)}
          </span>
        </li>
      ))}
    </ul>
  );
}

function ExternalLink({ href, children }: { href: string; children: ReactNode }) {
  return (
    <a href={href} target="_blank" rel="noopener noreferrer" className="underline underline-offset-4">
      {children}
    </a>
  );
}
