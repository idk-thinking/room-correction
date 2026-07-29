import { Link } from 'wouter';
import { AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';

export default function NotFound() {
  return (
    <div className="min-h-[100dvh] w-full flex items-center justify-center bg-background">
      <div className="text-center space-y-4">
        <AlertCircle className="w-16 h-16 text-muted-foreground mx-auto" />
        <h1 className="text-4xl font-bold font-mono">404</h1>
        <p className="text-muted-foreground font-mono text-sm">
          Page not found
        </p>
        <Link href="/">
          <Button className="font-mono">
            Return to Dashboard
          </Button>
        </Link>
      </div>
    </div>
  );
}
