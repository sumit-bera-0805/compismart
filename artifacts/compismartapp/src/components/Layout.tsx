import { Link, useLocation } from "wouter";
import { SiGoogleanalytics } from "react-icons/si";

export function Layout({ children }: { children: React.ReactNode }) {
  const [location] = useLocation();

  return (
    <div className="min-h-[100dvh] flex flex-col w-full">
      <header className="sticky top-0 z-50 w-full border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container flex h-14 max-w-screen-2xl items-center">
          <div className="mr-4 hidden md:flex">
            <Link href="/" className="mr-6 flex items-center space-x-2">
              <SiGoogleanalytics className="h-5 w-5 text-primary" />
              <span className="hidden font-bold sm:inline-block tracking-tight">
                CompiSMART
              </span>
            </Link>
            <nav className="flex items-center space-x-6 text-sm font-medium">
              <Link
                href="/"
                className={`transition-colors hover:text-foreground/80 ${
                  location === "/" ? "text-foreground" : "text-foreground/60"
                }`}
              >
                Dashboard
              </Link>
              <Link
                href="/history"
                className={`transition-colors hover:text-foreground/80 ${
                  location === "/history" ? "text-foreground" : "text-foreground/60"
                }`}
              >
                History
              </Link>
            </nav>
          </div>
        </div>
      </header>
      <main className="flex-1 w-full bg-muted/20">
        {children}
      </main>
    </div>
  );
}
