import { Link, useRouterState } from "@tanstack/react-router";
import * as Dialog from "@radix-ui/react-dialog";
import {
  ScanLine,
  Library,
  FileText,
  BookMarked,
  BarChart3,
  ClipboardCheck,
  Menu,
  X,
  Save,
  Moon,
  Sun,
} from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useTheme } from "@/components/ThemeProvider";

const tabs = [
  { to: "/", label: "Digitalizar", icon: ScanLine },
  { to: "/questoes", label: "Questões salvas", icon: Library },
  { to: "/revisao-interna", label: "Revisão interna", icon: ClipboardCheck },
  { to: "/catalogos", label: "Catálogos", icon: BookMarked },
  { to: "/analise-provas", label: "Análise de Provas", icon: BarChart3 },
  { to: "/documento", label: "Criar documento", icon: FileText },
] as const;

function currentModule(pathname: string) {
  if (pathname === "/revisar" || pathname.startsWith("/revisar/")) return tabs[0];
  return tabs.find(
    (tab) => pathname === tab.to || (tab.to !== "/" && pathname.startsWith(tab.to + "/")),
  );
}

const focusClass =
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background";

function NavigationLinks({
  pathname,
  lateral = false,
  onNavigate,
}: {
  pathname: string;
  lateral?: boolean;
  onNavigate?: () => void;
}) {
  const activeModule = currentModule(pathname);
  return tabs.map((tab) => {
    const Icon = tab.icon;
    const active = activeModule?.to === tab.to;
    return (
      <Link
        key={tab.to}
        to={tab.to}
        activeOptions={{ exact: true }}
        inactiveProps={active ? { "aria-current": "location" } : {}}
        aria-current={active ? (pathname === tab.to ? "page" : "location") : undefined}
        onClick={onNavigate}
        className={cn(
          "flex shrink-0 items-center gap-2 rounded-md text-sm whitespace-nowrap transition-colors",
          lateral ? "min-h-11 px-3 py-2.5" : "min-h-10 px-2.5 py-2",
          focusClass,
          active
            ? "bg-primary text-primary-foreground"
            : "text-muted-foreground hover:bg-muted hover:text-foreground",
        )}
      >
        <Icon className="size-4 shrink-0" aria-hidden="true" />
        {tab.label}
      </Link>
    );
  });
}

export function AppLayout({ children }: { children: ReactNode }) {
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const isReviewPage = pathname === "/revisar";
  const { theme, toggleTheme } = useTheme();
  const [menuOpen, setMenuOpen] = useState(false);
  const activeModule = currentModule(pathname);

  return (
    <div className="min-h-screen flex flex-col">
      <a
        href="#conteudo-principal"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-2 focus:z-[60] focus:rounded-md focus:bg-background focus:px-4 focus:py-2 focus:text-foreground focus:ring-2 focus:ring-ring"
      >
        Pular para o conteúdo principal
      </a>
      <Dialog.Root open={menuOpen} onOpenChange={setMenuOpen}>
        <header data-wd06-header className="border-b bg-navigation sticky top-0 z-30 backdrop-blur">
          <div className="mx-auto flex h-14 max-w-[90rem] items-center gap-2 px-3 sm:px-4">
            <Dialog.Trigger asChild>
              <Button
                type="button"
                variant="ghost"
                size="icon"
                className="size-11 shrink-0"
                aria-label="Abrir menu de navegação"
              >
                <Menu className="size-4 shrink-0" aria-hidden="true" />
              </Button>
            </Dialog.Trigger>
            <div className="flex min-w-0 flex-1 flex-col xl:flex-none">
              <Link
                to="/"
                aria-label="Digitalizador de Questões"
                className={cn(
                  "flex min-w-0 items-center gap-2 rounded-md font-semibold tracking-tight",
                  focusClass,
                )}
              >
                <ScanLine className="size-5 shrink-0 text-primary" aria-hidden="true" />
                <span className="truncate sm:hidden">Digitalizador</span>
                <span className="hidden truncate sm:inline">Digitalizador de Questões</span>
              </Link>
              {activeModule && (
                <span className="truncate text-xs text-muted-foreground xl:hidden">
                  {activeModule.label}
                </span>
              )}
            </div>
            <nav
              aria-label="Navegação principal"
              className="ml-auto hidden shrink-0 items-center gap-1 xl:flex"
            >
              <NavigationLinks pathname={pathname} />
            </nav>
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="size-11 shrink-0"
              onClick={toggleTheme}
              aria-label={theme === "dark" ? "Ativar tema claro" : "Ativar tema escuro"}
              title={theme === "dark" ? "Ativar tema claro" : "Ativar tema escuro"}
              aria-pressed={theme === "dark"}
            >
              {theme === "dark" ? (
                <Sun className="size-4" aria-hidden="true" />
              ) : (
                <Moon className="size-4" aria-hidden="true" />
              )}
            </Button>
          </div>
        </header>
        <Dialog.Portal>
          <Dialog.Overlay className="fixed inset-0 z-50 bg-black/50" data-wd06-overlay />
          <Dialog.Content
            data-wd06-drawer
            className="fixed inset-y-0 left-0 z-50 flex w-[min(20rem,92vw)] max-w-full flex-col overflow-y-auto border-r bg-navigation p-4 text-foreground shadow-xl focus:outline-none"
          >
            <div className="mb-4 flex items-center justify-between gap-2">
              <Dialog.Title className="text-base font-semibold">Navegação</Dialog.Title>
              <Dialog.Close asChild>
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  className="size-11 shrink-0"
                  aria-label="Fechar menu de navegação"
                >
                  <X className="size-4 shrink-0" aria-hidden="true" />
                </Button>
              </Dialog.Close>
            </div>
            <Dialog.Description className="sr-only">
              Escolha uma seção do Digitalizador.
            </Dialog.Description>
            <nav aria-label="Navegação lateral" className="flex flex-col gap-1">
              <NavigationLinks pathname={pathname} lateral onNavigate={() => setMenuOpen(false)} />
            </nav>
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
      <main id="conteudo-principal" tabIndex={-1} className={cn("flex-1", isReviewPage && "pb-28")}>
        {children}
      </main>
      <footer className="py-3 text-center text-meta text-muted-foreground">
        Criado por Isaac Jose
      </footer>
      {isReviewPage && <ReviewSaveDock />}
    </div>
  );
}

function ReviewSaveDock() {
  const [buttonLabel, setButtonLabel] = useState("Salvar revisão");
  const [disabled, setDisabled] = useState(false);

  useEffect(() => {
    let previousButton: HTMLButtonElement | null = null;
    let previousDisplay = "";

    const syncButton = () => {
      const target = findReviewSaveButton();
      if (previousButton && previousButton !== target) {
        previousButton.style.display = previousDisplay;
      }
      if (!target) {
        setButtonLabel("Salvar revisão");
        setDisabled(true);
        previousButton = null;
        return;
      }

      if (previousButton !== target) {
        previousDisplay = target.style.display;
        previousButton = target;
      }
      target.style.display = "none";
      setButtonLabel(target.textContent?.trim() || "Salvar revisão");
      setDisabled(target.disabled);
    };

    syncButton();
    const interval = window.setInterval(syncButton, 300);
    return () => {
      window.clearInterval(interval);
      if (previousButton) previousButton.style.display = previousDisplay;
    };
  }, []);

  const clickOriginalSave = () => {
    const target = findReviewSaveButton();
    if (!target || target.disabled) return;
    target.click();
  };

  return (
    <div className="fixed inset-x-0 bottom-0 z-40 border-t bg-background/95 px-4 py-3 shadow-[0_-8px_30px_rgba(15,23,42,0.12)] backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <p className="text-sm font-medium">Finalizou a revisão?</p>
          <p className="text-xs text-muted-foreground">Salve a questão aqui, sem precisar voltar para o topo da página.</p>
        </div>
        <Button type="button" className="gap-2" disabled={disabled} onClick={clickOriginalSave} data-review-save-dock="true">
          <Save className="size-4" /> {buttonLabel}
        </Button>
      </div>
    </div>
  );
}

function findReviewSaveButton() {
  const buttons = Array.from(document.querySelectorAll<HTMLButtonElement>("button:not([data-review-save-dock])"));
  return buttons.find((button) => button.textContent?.trim().startsWith("Salvar")) ?? null;
}
