import { Link, useRoute } from 'wouter';
import { Activity, Sliders, Upload } from 'lucide-react';
import { cn } from '@/lib/utils';

export function Sidebar() {
  const [isDashboard] = useRoute('/');
  const [isFilter] = useRoute('/filter');
  const [isExport] = useRoute('/export');

  const links = [
    { href: '/', label: 'Measurement', icon: Activity, active: isDashboard },
    { href: '/filter', label: 'Filter Design', icon: Sliders, active: isFilter },
    { href: '/export', label: 'Export', icon: Upload, active: isExport },
  ];

  return (
    <aside className="w-64 border-r border-border bg-card flex flex-col">
      <div className="p-6 border-b border-border">
        <h1 className="text-lg font-bold font-mono tracking-tight">
          ROOM CORRECTION
        </h1>
        <p className="text-xs text-muted-foreground mt-1">
          Acoustic DSP Workbench
        </p>
      </div>

      <nav className="flex-1 p-4 space-y-1">
        {links.map((link) => {
          const Icon = link.icon;
          return (
            <Link
              key={link.href}
              href={link.href}
              className={cn(
                'flex items-center gap-3 px-3 py-2.5 rounded text-sm font-medium transition-colors',
                link.active
                  ? 'bg-primary text-primary-foreground'
                  : 'text-muted-foreground hover:text-foreground hover:bg-muted'
              )}
              data-testid={`nav-${link.label.toLowerCase().replace(' ', '-')}`}
            >
              <Icon className="w-4 h-4" />
              {link.label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-border">
        <div className="text-xs text-muted-foreground space-y-1 font-mono">
          <div>CamillaDSP v2.x</div>
          <div>FIR Correction Engine</div>
        </div>
      </div>
    </aside>
  );
}
