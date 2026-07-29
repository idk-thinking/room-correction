import { useState } from 'react';
import {
  useGetMeasurementStatus,
  useExportCamillaDsp,
} from '@workspace/api-client-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Upload, AlertCircle, Loader2, CheckCircle2, Copy } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

export default function ExportPage() {
  const { toast } = useToast();
  const [exportResult, setExportResult] = useState<{
    filterWavPath: string;
    filterRawPath: string;
    configPath: string;
    camillaDspCommand: string;
  } | null>(null);

  const { data: status } = useGetMeasurementStatus();

  const exportMutation = useExportCamillaDsp({
    mutation: {
      onSuccess: (result) => {
        setExportResult(result);
        toast({
          title: 'Export successful',
          description: 'CamillaDSP files generated',
        });
      },
      onError: (error) => {
        toast({
          title: 'Export failed',
          description: error.error || 'Failed to export filter',
          variant: 'destructive',
        });
      },
    },
  });

  const handleExport = () => {
    exportMutation.mutate();
  };

  const copyToClipboard = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      toast({
        title: 'Copied',
        description: 'Command copied to clipboard',
      });
    } catch {
      toast({
        title: 'Copy failed',
        description: 'Could not copy to clipboard',
        variant: 'destructive',
      });
    }
  };

  const canExport = status?.hasFilter;

  return (
    <div className="flex-1 overflow-auto">
      <div className="max-w-7xl mx-auto p-8 space-y-6">
        <div>
          <h1 className="text-2xl font-bold font-mono mb-2">Export</h1>
          <p className="text-sm text-muted-foreground">
            Export filter for CamillaDSP integration
          </p>
        </div>

        {!canExport && (
          <Card className="border-destructive/50 bg-destructive/5">
            <CardHeader>
              <CardTitle className="text-sm font-mono flex items-center gap-2">
                <AlertCircle className="w-4 h-4" />
                No Filter Available
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs text-muted-foreground">
                Design a filter on the Filter Design page before exporting
              </p>
            </CardContent>
          </Card>
        )}

        <Card>
          <CardHeader>
            <CardTitle className="font-mono flex items-center gap-2">
              <Upload className="w-5 h-5" />
              Export CamillaDSP Configuration
            </CardTitle>
            <CardDescription className="font-mono text-xs">
              Generate WAV filter and YAML config files
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button
              onClick={handleExport}
              disabled={!canExport || exportMutation.isPending}
              className="w-full md:w-auto font-mono"
              data-testid="button-export"
            >
              {exportMutation.isPending ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Exporting...
                </>
              ) : (
                <>
                  <Upload className="w-4 h-4 mr-2" />
                  Export to CamillaDSP
                </>
              )}
            </Button>
          </CardContent>
        </Card>

        {exportResult && (
          <>
            <Card className="border-primary/50 bg-primary/5">
              <CardHeader>
                <CardTitle className="text-sm font-mono flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4" />
                  Export Complete
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div>
                  <Label className="text-xs font-mono text-muted-foreground">Filter WAV</Label>
                  <p className="text-sm font-mono mt-1" data-testid="text-filter-wav-path">
                    {exportResult.filterWavPath}
                  </p>
                </div>
                <div>
                  <Label className="text-xs font-mono text-muted-foreground">Filter RAW</Label>
                  <p className="text-sm font-mono mt-1" data-testid="text-filter-raw-path">
                    {exportResult.filterRawPath}
                  </p>
                </div>
                <div>
                  <Label className="text-xs font-mono text-muted-foreground">Config YAML</Label>
                  <p className="text-sm font-mono mt-1" data-testid="text-config-path">
                    {exportResult.configPath}
                  </p>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="font-mono text-sm">CamillaDSP Command</CardTitle>
                <CardDescription className="font-mono text-xs">
                  Run this command to start CamillaDSP with your correction filter
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="relative">
                  <pre className="text-xs font-mono bg-muted p-4 rounded overflow-x-auto" data-testid="text-camilladsp-command">
                    {exportResult.camillaDspCommand}
                  </pre>
                  <Button
                    size="sm"
                    variant="ghost"
                    className="absolute top-2 right-2"
                    onClick={() => copyToClipboard(exportResult.camillaDspCommand)}
                    data-testid="button-copy-command"
                  >
                    <Copy className="w-3 h-3" />
                  </Button>
                </div>
                <p className="text-xs text-muted-foreground">
                  Make sure CamillaDSP is installed and in your PATH
                </p>
              </CardContent>
            </Card>
          </>
        )}

        {!exportResult && canExport && (
          <Card className="border-dashed">
            <CardContent className="flex flex-col items-center justify-center py-16">
              <Upload className="w-12 h-12 text-muted-foreground mb-4" />
              <p className="text-sm text-muted-foreground font-mono">
                Ready to export
              </p>
              <p className="text-xs text-muted-foreground mt-1">
                Click Export to generate CamillaDSP files
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}

function Label({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={className}>{children}</div>;
}
