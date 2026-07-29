import { useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import {
  useGetMeasurementStatus,
  useDesignFilter,
  useGetCorrectedResponse,
  getGetMeasurementStatusQueryKey,
  getGetCorrectedResponseQueryKey,
} from '@workspace/api-client-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { CorrectedResponseChart } from '@/components/charts/corrected-response-chart';
import { Sliders, AlertCircle, Loader2 } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

export default function FilterPage() {
  const queryClient = useQueryClient();
  const { toast } = useToast();

  const [numTaps, setNumTaps] = useState('8192');
  const [targetStyle, setTargetStyle] = useState('flat');
  const [maxBoostDb, setMaxBoostDb] = useState('6');

  const { data: status } = useGetMeasurementStatus();
  const { data: correctedResponse } = useGetCorrectedResponse({
    query: {
      enabled: status?.hasFilter || false,
      queryKey: getGetCorrectedResponseQueryKey(),
    },
  });

  const designFilter = useDesignFilter({
    mutation: {
      onSuccess: (result) => {
        queryClient.invalidateQueries({ queryKey: getGetMeasurementStatusQueryKey() });
        queryClient.invalidateQueries({ queryKey: getGetCorrectedResponseQueryKey() });
        
        toast({
          title: 'Filter designed',
          description: `FIR filter created with ${result.numTaps} taps`,
        });
      },
      onError: (error) => {
        toast({
          title: 'Filter design failed',
          description: error.error || 'Failed to design filter',
          variant: 'destructive',
        });
      },
    },
  });

  const handleDesign = () => {
    designFilter.mutate({
      data: {
        numTaps: Number(numTaps),
        targetStyle,
        maxBoostDb: Number(maxBoostDb),
      },
    });
  };

  const canDesign = status?.hasMeasurement;

  return (
    <div className="flex-1 overflow-auto">
      <div className="max-w-7xl mx-auto p-8 space-y-6">
        <div>
          <h1 className="text-2xl font-bold font-mono mb-2">Filter Design</h1>
          <p className="text-sm text-muted-foreground">
            Configure and generate FIR correction filter
          </p>
        </div>

        {!canDesign && (
          <Card className="border-destructive/50 bg-destructive/5">
            <CardHeader>
              <CardTitle className="text-sm font-mono flex items-center gap-2">
                <AlertCircle className="w-4 h-4" />
                No Measurement Data
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs text-muted-foreground">
                Complete a measurement on the Dashboard before designing a filter
              </p>
            </CardContent>
          </Card>
        )}

        <Card>
          <CardHeader>
            <CardTitle className="font-mono flex items-center gap-2">
              <Sliders className="w-5 h-5" />
              Filter Configuration
            </CardTitle>
            <CardDescription className="font-mono text-xs">
              Adjust FIR filter parameters
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid gap-6 md:grid-cols-3">
              <div className="space-y-2">
                <Label htmlFor="numTaps" className="font-mono text-xs">
                  Number of Taps
                </Label>
                <Input
                  id="numTaps"
                  type="number"
                  value={numTaps}
                  onChange={(e) => setNumTaps(e.target.value)}
                  className="font-mono"
                  min="512"
                  max="32768"
                  step="512"
                  disabled={!canDesign}
                  data-testid="input-num-taps"
                />
                <p className="text-xs text-muted-foreground">
                  Higher = better resolution, more CPU
                </p>
              </div>

              <div className="space-y-2">
                <Label htmlFor="targetStyle" className="font-mono text-xs">
                  Target Curve
                </Label>
                <Select value={targetStyle} onValueChange={setTargetStyle} disabled={!canDesign}>
                  <SelectTrigger id="targetStyle" className="font-mono" data-testid="select-target-style">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="flat">Flat</SelectItem>
                    <SelectItem value="harman">Harman</SelectItem>
                    <SelectItem value="custom">Custom</SelectItem>
                  </SelectContent>
                </Select>
                <p className="text-xs text-muted-foreground">
                  Desired response characteristic
                </p>
              </div>

              <div className="space-y-2">
                <Label htmlFor="maxBoost" className="font-mono text-xs">
                  Max Boost (dB)
                </Label>
                <Input
                  id="maxBoost"
                  type="number"
                  value={maxBoostDb}
                  onChange={(e) => setMaxBoostDb(e.target.value)}
                  className="font-mono"
                  min="0"
                  max="12"
                  step="0.5"
                  disabled={!canDesign}
                  data-testid="input-max-boost"
                />
                <p className="text-xs text-muted-foreground">
                  Limit maximum boost to prevent clipping
                </p>
              </div>
            </div>

            <Button
              onClick={handleDesign}
              disabled={!canDesign || designFilter.isPending}
              className="w-full md:w-auto font-mono"
              data-testid="button-design-filter"
            >
              {designFilter.isPending ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Designing Filter...
                </>
              ) : (
                'Design Filter'
              )}
            </Button>
          </CardContent>
        </Card>

        {correctedResponse && (
          <Card>
            <CardHeader>
              <CardTitle className="font-mono">Before / After Correction</CardTitle>
              <CardDescription className="font-mono text-xs">
                Predicted frequency response with filter applied
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-[400px]" data-testid="chart-corrected-response">
                <CorrectedResponseChart
                  freqs={correctedResponse.freqs}
                  beforeDb={correctedResponse.beforeDb}
                  afterDb={correctedResponse.afterDb}
                />
              </div>
            </CardContent>
          </Card>
        )}

        {!correctedResponse && canDesign && (
          <Card className="border-dashed">
            <CardContent className="flex flex-col items-center justify-center py-16">
              <Sliders className="w-12 h-12 text-muted-foreground mb-4" />
              <p className="text-sm text-muted-foreground font-mono">
                No filter designed yet
              </p>
              <p className="text-xs text-muted-foreground mt-1">
                Configure parameters and click Design Filter
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
