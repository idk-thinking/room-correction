import { useEffect, useRef, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import {
  useGetMeasurementStatus,
  useStartMeasurement,
  useGetMeasurementJob,
  useGetFrequencyResponse,
  getGetMeasurementStatusQueryKey,
  getGetFrequencyResponseQueryKey,
  getGetMeasurementJobQueryKey,
} from '@workspace/api-client-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { FrequencyResponseChart } from '@/components/charts/frequency-response-chart';
import { Activity, PlayCircle, Loader2 } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

export default function Dashboard() {
  const queryClient = useQueryClient();
  const { toast } = useToast();
  const [pollingEnabled, setPollingEnabled] = useState(false);
  const pollIntervalRef = useRef<NodeJS.Timeout | null>(null);

  const { data: status, isLoading: statusLoading } = useGetMeasurementStatus();
  const { data: frequencyResponse } = useGetFrequencyResponse({
    query: {
      enabled: status?.hasMeasurement || false,
      queryKey: getGetFrequencyResponseQueryKey(),
    },
  });

  const { data: jobStatus } = useGetMeasurementJob({
    query: {
      enabled: pollingEnabled,
      queryKey: getGetMeasurementJobQueryKey(),
      refetchInterval: pollingEnabled ? 1500 : false,
    },
  });

  const startMeasurement = useStartMeasurement({
    mutation: {
      onSuccess: () => {
        setPollingEnabled(true);
        toast({
          title: 'Measurement started',
          description: 'Running acoustic sweep...',
        });
      },
      onError: (error) => {
        toast({
          title: 'Measurement failed',
          description: error.error || 'Failed to start measurement',
          variant: 'destructive',
        });
      },
    },
  });

  // Monitor job completion
  useEffect(() => {
    if (jobStatus && !jobStatus.running && pollingEnabled) {
      setPollingEnabled(false);
      
      queryClient.invalidateQueries({ queryKey: getGetMeasurementStatusQueryKey() });
      queryClient.invalidateQueries({ queryKey: getGetFrequencyResponseQueryKey() });

      if (jobStatus.exitCode === 0) {
        toast({
          title: 'Measurement complete',
          description: 'Frequency response captured successfully',
        });
      } else {
        toast({
          title: 'Measurement failed',
          description: 'Check logs for details',
          variant: 'destructive',
        });
      }
    }
  }, [jobStatus, pollingEnabled, queryClient, toast]);

  // Cleanup polling on unmount
  useEffect(() => {
    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
      }
    };
  }, []);

  const isMeasuring = status?.isMeasuring || (pollingEnabled && jobStatus?.running);

  return (
    <div className="flex-1 overflow-auto">
      <div className="max-w-7xl mx-auto p-8 space-y-6">
        <div>
          <h1 className="text-2xl font-bold font-mono mb-2">Measurement</h1>
          <p className="text-sm text-muted-foreground">
            Capture room frequency response with test sweep
          </p>
        </div>

        <div className="grid gap-6 md:grid-cols-3">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-mono">Status</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-2">
                <Activity className={`w-4 h-4 ${status?.hasMeasurement ? 'text-primary' : 'text-muted-foreground'}`} />
                <span className="text-xs font-mono">
                  {statusLoading ? 'Loading...' : status?.hasMeasurement ? 'READY' : 'NO DATA'}
                </span>
              </div>
              {status?.lastMeasuredAt && (
                <p className="text-xs text-muted-foreground mt-2 font-mono">
                  Last: {new Date(status.lastMeasuredAt).toLocaleString()}
                </p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-mono">Filter</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${status?.hasFilter ? 'bg-primary' : 'bg-muted-foreground'}`} />
                <span className="text-xs font-mono">
                  {status?.hasFilter ? 'DESIGNED' : 'NOT DESIGNED'}
                </span>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-mono">Action</CardTitle>
            </CardHeader>
            <CardContent>
              <Button
                onClick={() => startMeasurement.mutate()}
                disabled={isMeasuring || startMeasurement.isPending}
                className="w-full font-mono text-xs"
                data-testid="button-start-measurement"
              >
                {isMeasuring ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Measuring...
                  </>
                ) : (
                  <>
                    <PlayCircle className="w-4 h-4 mr-2" />
                    Start Measurement
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>

        {isMeasuring && jobStatus && (
          <Card className="border-primary/50 bg-primary/5">
            <CardHeader>
              <CardTitle className="text-sm font-mono flex items-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin" />
                Measurement in Progress
              </CardTitle>
              <CardDescription className="font-mono text-xs">
                Running acoustic sweep (5s) + processing
              </CardDescription>
            </CardHeader>
            {jobStatus.log && (
              <CardContent>
                <pre className="text-xs font-mono text-muted-foreground whitespace-pre-wrap bg-muted p-3 rounded">
                  {jobStatus.log}
                </pre>
              </CardContent>
            )}
          </Card>
        )}

        {frequencyResponse && (
          <Card>
            <CardHeader>
              <CardTitle className="font-mono">Frequency Response</CardTitle>
              <CardDescription className="font-mono text-xs">
                Raw measurement and 1/3-octave smoothed response
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-[400px]" data-testid="chart-frequency-response">
                <FrequencyResponseChart
                  freqs={frequencyResponse.freqs}
                  magnitudeDb={frequencyResponse.magnitudeDb}
                  smoothedDb={frequencyResponse.smoothedDb}
                />
              </div>
            </CardContent>
          </Card>
        )}

        {!frequencyResponse && !isMeasuring && (
          <Card className="border-dashed">
            <CardContent className="flex flex-col items-center justify-center py-16">
              <Activity className="w-12 h-12 text-muted-foreground mb-4" />
              <p className="text-sm text-muted-foreground font-mono">
                No measurement data available
              </p>
              <p className="text-xs text-muted-foreground mt-1">
                Start a measurement to capture frequency response
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
