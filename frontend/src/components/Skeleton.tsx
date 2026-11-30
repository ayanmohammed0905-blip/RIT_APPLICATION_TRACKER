export function SkeletonBlock({ className = "" }: { className?: string }) {
  return (
    <div
      className={`animate-pulse rounded-lg bg-slate-800/75 ${className}`}
    />
  );
}

export function CitizenDashboardSkeleton() {
  return (
    <div className="space-y-4">
      <div className="grid gap-4 md:grid-cols-2">
        {[1, 2, 3, 4].map((item) => (
          <div
            key={item}
            className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-3"
          >
            <div className="flex items-center justify-between">
              <SkeletonBlock className="h-4 w-28" />
              <SkeletonBlock className="h-5 w-24 rounded-full" />
            </div>
            <SkeletonBlock className="h-5 w-3/4" />
            <SkeletonBlock className="h-4 w-full" />
            <div className="flex justify-between pt-2">
              <SkeletonBlock className="h-3 w-36" />
              <SkeletonBlock className="h-3 w-20" />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function StaffQueueSkeleton() {
  return (
    <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900/60">
      <div className="border-b border-slate-800 bg-slate-950/70 px-4 py-3.5">
        <SkeletonBlock className="h-4 w-64" />
      </div>
      <div className="divide-y divide-slate-800/80">
        {[1, 2, 3, 4, 5].map((row) => (
          <div
            key={row}
            className="flex flex-wrap items-center justify-between gap-4 px-4 py-4"
          >
            <SkeletonBlock className="h-4 w-28" />
            <SkeletonBlock className="h-4 w-56" />
            <SkeletonBlock className="h-4 w-32" />
            <SkeletonBlock className="h-5 w-20 rounded-full" />
            <SkeletonBlock className="h-5 w-24 rounded-full" />
            <SkeletonBlock className="h-7 w-16" />
          </div>
        ))}
      </div>
    </div>
  );
}

export function ApplicationDetailSkeleton() {
  return (
    <div className="space-y-6">
      <SkeletonBlock className="h-4 w-36" />
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 space-y-5">
        <div className="flex flex-wrap gap-2">
          <SkeletonBlock className="h-6 w-32" />
          <SkeletonBlock className="h-6 w-24 rounded-full" />
          <SkeletonBlock className="h-6 w-28 rounded-full" />
        </div>
        <SkeletonBlock className="h-8 w-2/3" />
        <div className="grid gap-4 border-t border-slate-800 pt-5 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((col) => (
            <div key={col} className="space-y-2">
              <SkeletonBlock className="h-3 w-20" />
              <SkeletonBlock className="h-4 w-36" />
            </div>
          ))}
        </div>
        <SkeletonBlock className="h-28 w-full rounded-xl" />
      </div>
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-7 rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-4">
          <SkeletonBlock className="h-5 w-40" />
          <SkeletonBlock className="h-20 w-full" />
          <SkeletonBlock className="h-20 w-full" />
        </div>
        <div className="lg:col-span-5 rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-4">
          <SkeletonBlock className="h-5 w-36" />
          <SkeletonBlock className="h-24 w-full" />
        </div>
      </div>
    </div>
  );
}
