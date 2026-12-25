/** Grey shapes where the results will appear, shown while a run is working. */
export function RunSkeleton() {
  return (
    <div className="run-skeleton" aria-hidden="true">
      <div className="skeleton skeleton-wide" />
      <div className="skeleton" />
      <div className="skeleton" />
    </div>
  );
}
