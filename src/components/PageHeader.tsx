import type { ReactNode } from "react";

export function PageHeader({ children }: { children: ReactNode }) {
  return (
    <header data-page-header className="wd-region-after">
      {children}
    </header>
  );
}

export function PageActions({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div role="group" aria-label={label} data-page-actions>
      {children}
    </div>
  );
}
